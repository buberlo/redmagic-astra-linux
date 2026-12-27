#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract and inventory flattened device trees without mounting Android images."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

FDT = bytes.fromhex("d00dfeed")
DTBO = bytes.fromhex("d7b7ab1e")
GZIP = b"\x1f\x8b"
LZ4 = (bytes.fromhex("02214c18"), bytes.fromhex("04224d18"))
STOCK = Path("/tmp/sm8750-refs/Astroid/stock/kernel/NP05J_3.0.0.0.0A16/vendor_boot.img")
MAX_INFLATED = 512 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def align(n, page=4):
    return (n + page - 1) // page * page


def unpack(fmt, data, pos=0):
    require(pos + struct.calcsize(fmt) <= len(data), f"truncated field at {pos:#x}")
    return struct.unpack_from(fmt, data, pos)


def cstring(data, start, end):
    stop = data.find(b"\0", start, end)
    require(stop >= 0, "missing FDT name terminator")
    return data[start:stop].decode("ascii"), stop + 1


def read_fdt(data, start):
    """Check the block layout and token stream, independent of host dtc."""
    magic, size, tree, strings, reserve, version, last, _, nstrings = unpack(
        ">9I", data, start)
    require(magic == int.from_bytes(FDT, "big") and start + size <= len(data),
            "invalid FDT magic or totalsize")
    require(version in (16, 17) and last <= version, "invalid or unsupported FDT version")
    end = tree + unpack(">I", data, start + 36)[0] if version == 17 else strings
    require(40 <= reserve < tree < end <= strings <= strings + nstrings <= size
            and not (reserve % 8 or tree % 4 or end % 4), "invalid FDT block layout")
    blob = data[start:start + size]
    while reserve + 16 <= tree:
        if blob[reserve:reserve + 16] == bytes(16):
            break
        reserve += 16
    else:
        raise ValueError("unterminated FDT reservation map")

    nodes = {}
    stack = []
    pos = tree
    while pos < end:
        token, = unpack(">I", blob, pos)
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            name, pos = cstring(blob, pos, end)
            pos = align(pos)
            require("/" not in name and (bool(name) if stack else not name and not nodes),
                    "invalid FDT node name or root")
            path = stack[-1].rstrip("/") + "/" + name if stack else "/"
            require(path not in nodes, f"duplicate FDT node {path}")
            stack.append(path)
            nodes[path] = {}
        elif token == 2:  # FDT_END_NODE
            require(stack, "unbalanced FDT end node")
            stack.pop()
        elif token == 3:  # FDT_PROP
            length, offset = unpack(">II", blob, pos)
            pos += 8
            require(stack and pos + length <= end and offset < nstrings,
                    "invalid FDT property bounds")
            key, _ = cstring(blob, strings + offset, strings + nstrings)
            props = nodes[stack[-1]]
            require(key and key not in props, f"invalid or duplicate property {key}")
            props[key] = blob[pos:pos + length]
            pos = align(pos + length)
        elif token == 9:  # FDT_END
            require(nodes and not stack and (version == 16 or pos == end),
                    "invalid FDT end token")
            return blob, nodes
        elif token != 4:  # FDT_NOP
            raise ValueError(f"unknown FDT token {token:#x}")
    raise ValueError("missing FDT end token")


def strings(value):
    return value.rstrip(b"\0").decode("utf-8", "replace").split("\0") if value else []


def string(props, key):
    return next(iter(strings(props.get(key))), None)


def cells(value):
    if not value:
        return []
    if len(value) % 4:  # Some unrelated devices use byte-valued reg properties.
        return value.hex()
    return [v for v, in struct.iter_unpack(">I", value)]


# Match node names and compatibles, never the entire parent path. These are
# discovery hints, including disabled devices and unapplied overlay fragments.
MATCH = {
    "panels": r"panel|qcom,mdss[_-]dsi|dsi[_-](?:cmd|video)",
    "touch": r"touch|synaptics|himax|goodix|focaltech|novatek|syna,|edt,edt-ft",
    "fan_pwm": r"fan|pwm",
    "regulators": r"regulator|rpmh-vreg",
    "ufs": r"ufs|ufshc",
    "usb": r"usb|dwc3|type-?c|ucsi|xhci",
    "pmics": r"qcom,[^ ]*pmic|\bpm[a-z]?8[0-9x]{3}|^pmic(?:@| )",
}


def inventory(nodes):
    root = nodes["/"]
    chosen = nodes.get("/chosen", {})
    info = {
        "model": string(root, "model"),
        "compatible": strings(root.get("compatible")),
        "qcom,msm-id": cells(root.get("qcom,msm-id")),
        "qcom,board-id": cells(root.get("qcom,board-id")),
        "chosen": {key: string(chosen, key) for key in ("bootargs", "stdout-path")},
        "memory": [], "reserved-memory": [], **{key: [] for key in MATCH},
    }
    for path, props in nodes.items():
        if path == "/" or path.startswith("/__"):
            continue
        name = path.rsplit("/", 1)[-1]
        compat = strings(props.get("compatible"))
        label = " ".join([name, *compat]).lower()
        groups = [key for key, pattern in MATCH.items() if re.search(pattern, label)]
        if name.split("@")[0] == "memory" or string(props, "device_type") == "memory":
            groups.append("memory")
        if path.rsplit("/", 1)[0].endswith("/reserved-memory"):
            groups.append("reserved-memory")
        if "regulator-name" in props:
            groups.append("regulators")
        if "pwms" in props or "#pwm-cells" in props:
            groups.append("fan_pwm")
        if any(k.startswith(("qcom,mdss-dsi-panel", "qcom,mdss_dsi")) for k in props):
            groups.append("panels")
        if not groups:
            continue
        item = {"path": path, "name": name, "compatible": compat,
                "reg": cells(props.get("reg")), "no-map": "no-map" in props}
        for key in ("status", "regulator-name", "qcom,mdss-dsi-panel-name"):
            if key in props:
                item[key] = string(props, key)
        for group in set(groups):
            info[group].append(item)
    return info


def page_size(page):
    require(page >= 512 and page & (page - 1) == 0, f"invalid page size {page}")
    return page


def boot_sections(data, meta):
    """Return bounded (name, offset, length) sections. Android fields are LE."""
    vendor = data.startswith(b"VNDRBOOT")
    version, = unpack("<I", data, 8 if vendor else 40)
    meta.update(format="vendor_boot" if vendor else "boot", version=version)
    if vendor:
        require(version in (3, 4), f"unsupported vendor_boot v{version}")
        page, = unpack("<I", data, 12)
        ramdisk, = unpack("<I", data, 24)
        header, dtb = unpack("<II", data, 2096)
        require(header == (2128 if version == 4 else 2112), "bad vendor_boot header size")
        sizes = [("vendor_ramdisk", ramdisk), ("dtb", dtb)]
        if version == 4:
            table, count, stride, config = unpack("<4I", data, 2112)
            require(table == count * stride and (stride >= 108 or not count),
                    "invalid vendor ramdisk table size or stride")
            sizes.extend([("ramdisk_table", table), ("bootconfig", config)])
    elif version in (3, 4):
        page = 4096
        kernel, ramdisk, _, header = unpack("<4I", data, 8)
        require(header == (1584 if version == 4 else 1580), "bad boot header size")
        sizes = [("kernel", kernel), ("ramdisk", ramdisk)]
        if version == 4:
            sizes.append(("signature", unpack("<I", data, 1580)[0]))
    else:
        require(version in (0, 1, 2), f"unsupported boot v{version}")
        kernel, _, ramdisk, _, second, _, _, page = unpack("<8I", data, 8)
        header = (1632, 1648, 1660)[version]
        sizes = [("kernel", kernel), ("ramdisk", ramdisk), ("second", second)]
        if version >= 1:
            recovery, recovery_offset, declared = unpack("<IQI", data, 1632)
            require(header == declared, "bad legacy boot header size")
            sizes.append(("recovery_dtbo", recovery))
        if version == 2:
            sizes.append(("dtb", unpack("<I", data, 1648)[0]))

    meta.update(page_size=page_size(page), header_size=header, sections={})
    require(header <= len(data), "truncated Android header")
    if not vendor:
        require(page >= header, "boot header exceeds page")
    offset = align(header, page)
    parts = []
    for name, size in sizes:
        if not size:
            continue
        if name == "recovery_dtbo":
            require(recovery_offset >= offset and recovery_offset % page == 0,
                    "invalid recovery_dtbo offset")
            offset = recovery_offset
        require(offset + size <= len(data), f"truncated {name} section at {offset:#x}")
        meta["sections"][name] = {"offset": offset, "size": size}
        if name == "ramdisk_table":
            entries = []
            for i in range(count):
                length, pos, kind, label, *board = unpack("<3I32s16I", data, offset + i * stride)
                require(pos + length <= ramdisk, f"vendor ramdisk entry {i} out of bounds")
                entries.append({"size": length, "offset": pos, "type": kind,
                                "name": label.split(b"\0")[0].decode("utf-8", "replace"),
                                "board_id": board})
            meta["ramdisk_table"] = entries
        elif name == "bootconfig":
            meta[name] = data[offset:offset + size].rstrip(b"\0").decode("utf-8", "replace")
        elif name != "signature":
            parts.append((name, offset, size))
        offset += align(size, page)

    # v4 ramdisk fragments can be compressed independently.
    if meta.get("ramdisk_table"):
        base = meta["sections"]["vendor_ramdisk"]["offset"] if ramdisk else 0
        parts = [(f"ramdisk[{i}]", base + e["offset"], e["size"])
                 for i, e in enumerate(meta["ramdisk_table"]) if e["size"]] + [
                     part for part in parts if part[0] != "vendor_ramdisk"]
    return parts


def dtbo_entries(data, meta):
    _, total, header, stride, count, offset, page, version = unpack(">8I", data)
    end = offset + count * stride
    require(version in (0, 1) and count and 32 <= header <= offset and stride >= 32
            and end <= total <= len(data), "invalid DTBO header, table or total size")
    meta.update(format="dtbo", version=version, total_size=total, page_size=page_size(page),
                entry_size=stride, entries=[])
    for i in range(count):
        size, pos, ident, rev, *custom = unpack(">8I", data, offset + i * stride)
        require(size and end <= pos and pos + size <= total, f"invalid DTBO entry {i} bounds")
        entry = {"index": i, "dt_size": size, "dt_offset": pos, "id": ident,
                 "rev": rev, "custom": custom[version:]}
        if version == 1:
            entry["flags"] = custom[0]
        meta["entries"].append(entry)
    return meta["entries"]


def inflate(data, wbits):
    decoder = zlib.decompressobj(wbits)
    result = decoder.decompress(data, MAX_INFLATED + 1)
    require(len(result) <= MAX_INFLATED and decoder.eof, "truncated or oversized compressed stream")
    return result, decoder.unused_data


def unlz4(data):
    # Keep an appended DTB out of the CLI's input. Legacy frames end at
    # EOF or the next magic. Modern frames have a zero-length end block.
    legacy = data.startswith(LZ4[0])
    if legacy:
        end = 4
        while end < len(data) and not data.startswith((FDT, DTBO, GZIP, *LZ4), end):
            size, = unpack("<I", data, end)
            require(0 < size <= len(data) - end - 4, "invalid legacy lz4 block")
            end += 4 + size
        require(end > 4, "empty legacy lz4 stream")
    else:
        flags, = unpack("B", data, 4)
        end = 7 + (8 if flags & 8 else 0) + (4 if flags & 1 else 0)
        while True:
            size, = unpack("<I", data, end)
            end += 4
            if not size:
                end += 4 if flags & 4 else 0
                break
            end += (size & 0x7fffffff) + (4 if flags & 16 else 0)
        require(end <= len(data), "truncated lz4 frame")
    result = subprocess.run(["lz4", "-dc"], input=data[:end], capture_output=True)
    require(result.returncode == 0, "lz4 decompression failed: " +
            result.stderr.decode(errors="replace").strip())
    return result.stdout, data[end:]


def scan(data, meta, base=0, origin="file", depth=0, section="payload", entry=None):
    """Yield original FDT bytes with offsets relative to their containing stream."""
    require(depth < 12, "too many nested containers")
    meta.update(offset=base, origin=origin, size=len(data))
    if data.startswith((b"ANDROID!", b"VNDRBOOT")):
        for name, pos, size in boot_sections(data, meta):
            child = meta["sections"].setdefault(name, {})
            yield from scan(data[pos:pos + size], child, base + pos, origin, depth + 1, name)
        return
    if data.startswith(DTBO):
        for item in dtbo_entries(data, meta):
            pos = item["dt_offset"]
            payload = data[pos:pos + item["dt_size"]]
            method = item.get("flags", 0) & 0xf
            require(method in (0, 1, 2), "unsupported DTBO compression")
            if method:
                payload, rest = inflate(payload, 15 if method == 1 else 31)
                require(not rest.strip(b"\0"), "trailing compressed DTBO data")
            require(payload.startswith(FDT), f"missing FDT in DTBO entry {item['index']}")
            yield from scan(payload, {}, 0 if method else base + pos,
                            f"{origin}+{base+pos:#x} inflated" if method else origin,
                            depth + 1, "dtbo", item)
        return
    if data.startswith((GZIP, *LZ4)):
        kind = "gzip" if data.startswith(GZIP) else "lz4"
        meta.update(format=kind, payload={})
        if kind == "gzip":
            inflated, rest = inflate(data, 31)
        elif shutil.which("lz4"):
            inflated, rest = unlz4(data)
        else:
            require(section.startswith(("ramdisk", "vendor_ramdisk")),
                    "lz4 CLI required for this payload")
            meta["warning"] = "lz4 missing, compressed ramdisk skipped"
            print("Warning:", meta["warning"], file=sys.stderr)
            return
        yield from scan(inflated, meta["payload"], 0, f"{origin}+{base:#x} {kind}",
                        depth + 1, section, entry)
        if rest.strip(b"\0"):
            # A compressed kernel can be followed by uncompressed DTBs.
            meta["trailer"] = {}
            yield from scan(rest, meta["trailer"], base + len(data) - len(rest),
                            origin, depth + 1, section, entry)
        return

    meta["format"] = "fdt" if data.startswith(FDT) else "blob"
    pos = data.find(FDT)
    require(section not in ("dtb", "dtbo", "recovery_dtbo") or pos >= 0,
            f"missing FDT in {section}")
    while pos >= 0:
        try:
            blob, nodes = read_fdt(data, pos)
        except ValueError as exc:
            raise ValueError(f"{origin} at {base+pos:#x}: {exc}") from exc
        record = {"section": section, "origin": origin, "offset": base + pos,
                  "size": len(blob), "sha256": hashlib.sha256(blob).hexdigest(),
                  **inventory(nodes)}
        if entry is not None:
            record["dt_entry"] = entry
        yield blob, record
        pos = data.find(FDT, pos + len(blob))


def display(value):
    if isinstance(value, list):
        return " ".join(hex(v) if isinstance(v, int) else v for v in value) or "-"
    return "-" if value is None else str(value)


def markdown(report):
    lines = ["# Device tree inventory", "", "## Inputs", ""]
    for image in report["images"]:
        lines.append(f"    {image['source']} ({image['format']}): {image['count']} trees")
    lines += ["", "Offsets refer to the indicated stream. Cell values are hexadecimal.",
              "Hardware matches include disabled nodes and unapplied overlays.", ""]
    for tree in report["dtbs"]:
        lines += [f"## {tree['file']}", ""]
        for key in ("source", "section", "origin", "offset", "size", "sha256", "model",
                    "compatible", "qcom,msm-id", "qcom,board-id"):
            lines.append(f"    {key}: {display(tree[key])}")
        if "dt_entry" in tree:
            lines.append("    dt_entry: " + json.dumps(tree["dt_entry"]))
        for key, value in tree["chosen"].items():
            lines.append(f"    chosen/{key}: {display(value)}")
        for group in ("memory", "reserved-memory", *MATCH):
            lines += ["", f"### {group} ({len(tree[group])})", ""]
            for item in tree[group]:
                details = [f"{k}={display(v)}" for k, v in item.items() if k not in ("path", "name")]
                lines.append(f"    {item['path']}  " + "  ".join(details))
        lines.append("")
    return "\n".join(lines)


def extract(inputs, out, prefix, decompile):
    require(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", prefix),
            "--report-prefix must be a plain filename stem")
    sources = []
    out = out.resolve()
    for path in inputs:
        if path.is_dir():
            sources.extend(p for p in sorted(path.rglob("*")) if p.is_file()
                           and not p.is_symlink() and out not in p.resolve().parents)
        else:
            require(path.is_file(), f"missing input: {path}")
            sources.append(path)
    require(sources, "no input files found")
    dtc = shutil.which("dtc") if decompile else None
    if decompile and not dtc:
        print("Warning: dtc unavailable, skipping DTS output", file=sys.stderr)
    report = {"images": [], "dtbs": []}
    out.mkdir(parents=True, exist_ok=True)
    # Stage in a private directory. Replace destination entries without ever
    # opening pre-existing output files (which may be symlinks or hard links).
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for src in sources:
            image = {"source": str(src), "count": 0}
            report["images"].append(image)
            try:
                for blob, record in scan(src.read_bytes(), image):
                    index = len(report["dtbs"])
                    overlay = "dt_entry" in record or src.suffix.lower() == ".dtbo"
                    stem = f"{prefix}-{index:03d}"
                    name = stem + (".dtbo" if overlay else ".dtb")
                    record.update(index=index, source=str(src), file=name)
                    (stage / name).write_bytes(blob)
                    if dtc:
                        record["dts"] = stem + ".dts"
                        subprocess.run([dtc, "-q", "-I", "dtb", "-O", "dts",
                                        "-o", stage / record["dts"], stage / name], check=True)
                    report["dtbs"].append(record)
                    image["count"] += 1
                if src.suffix.lower() in (".dtb", ".dtbo"):
                    require(image["count"], "no FDT found")
            except (ValueError, zlib.error, subprocess.CalledProcessError) as exc:
                raise ValueError(f"{src}: {exc}") from exc
            print(f"{src}: {image['count']} DTB(s)")
        (stage / f"{prefix}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        (stage / f"{prefix}.md").write_text(markdown(report), encoding="utf-8")
        files = list(stage.iterdir())
        originals = {p.resolve() for p in sources}
        for path in files:
            require(out / path.name not in originals, f"output would replace input {path.name}")
        for path in files:
            path.replace(out / path.name)
    return report


# All device data below is synthetic test input.
TEST_DTS = """/dts-v1/;
/ {
    model = "Extraction test";
    compatible = "test,tablet", "test,soc";
    qcom,msm-id = <1 2>;
    qcom,board-id = <3 4>;
    #address-cells = <1>;
    #size-cells = <1>;
    chosen { stdout-path = "serial0"; bootargs = "test"; };
    memory@0 { device_type = "memory"; reg = <0 0x2000>; };
    reserved-memory {
        #address-cells = <1>;
        #size-cells = <1>;
        ranges;
        test@1000 { reg = <0x1000 0x100>; no-map; };
    };
    dsi { panel { compatible = "test,dsi-panel"; }; };
    touchscreen { compatible = "goodix,test"; };
    fan { compatible = "pwm-fan"; };
};
"""


def self_test(tmp):
    require(shutil.which("dtc"), "--self-test requires dtc")
    source = tmp / "test.dts"
    source.write_text(TEST_DTS, encoding="utf-8")
    blob = subprocess.check_output(["dtc", "-I", "dts", "-O", "dtb", source])
    page = 4096
    header = bytearray(page)
    struct.pack_into("<8sII", header, 0, b"VNDRBOOT", 4, page)
    struct.pack_into("<I", header, 24, 4)
    struct.pack_into("<IIQ4I", header, 2096, 2128, len(blob), 0, 108, 1, 108, 4)
    vendor = (header + b"test".ljust(page, b"\0") + blob.ljust(align(len(blob), page), b"\0")
              + struct.pack("<III", 4, 0, 1).ljust(page, b"\0") + b"a=b\n")
    table = DTBO + struct.pack(">7I", 64 + len(blob), 32, 32, 1, 32, page, 0)
    overlay = table + struct.pack(">8I", len(blob), 64, 10, 20, 1, 2, 3, 4) + blob
    tests = {"vendor.img": (vendor, [2 * page]), "dtbo.img": (overlay, [64]),
             "concat.gz": (gzip.compress(blob * 2), [0, len(blob)]),
             "embedded.bin": (b"prefix" + blob, [6])}
    for version, size in enumerate((1632, 1648, 1660, 1580, 1584)):
        boot = bytearray(page)
        struct.pack_into("<8sI", boot, 0, b"ANDROID!", len(blob))
        struct.pack_into("<I", boot, 40, version)
        if version < 3:
            struct.pack_into("<I", boot, 36, page)
            if version:
                struct.pack_into("<I", boot, 1644, size)
        else:
            struct.pack_into("<I", boot, 20, size)
        tests[f"boot-v{version}.img"] = (boot + blob, [page])
    if shutil.which("lz4"):
        for variant, options in (("legacy", ["-l"]), ("frame", [])):
            packed = subprocess.check_output(["lz4", "-c", *options], input=blob)
            tests[f"{variant}.lz4"] = (packed + blob, [0, len(packed)])
    for name, (payload, offsets) in tests.items():
        path = tmp / name
        path.write_bytes(payload)
        out = tmp / (name + "-out")
        extract([path], out, "inventory", True)
        report = json.loads((out / "inventory.json").read_text(encoding="utf-8"))
        records = report["dtbs"]
        if name == "vendor.img":
            image = report["images"][0]
            require(image["bootconfig"] == "a=b\n" and image["ramdisk_table"][0]["size"] == 4,
                    "incorrect vendor_boot table or bootconfig")
        require([r["offset"] for r in records] == offsets, f"{name}: offset or count mismatch")
        for record in records:
            require((out / record["file"]).read_bytes() == blob, f"{name}: DTB differs")
            require((out / record["dts"]).is_file(), f"{name}: missing DTS")
            require(record["model"] == "Extraction test" and record["qcom,board-id"] == [3, 4]
                    and record["reserved-memory"][0]["no-map"], f"{name}: metadata mismatch")
            for key, node in (("panels", "panel"), ("touch", "touchscreen"), ("fan_pwm", "fan")):
                require(any(n["name"] == node for n in record[key]), f"{name}: missing {key}")
            if name == "dtbo.img":
                require(record["dt_entry"]["custom"] == [1, 2, 3, 4], "incorrect DTBO fields")
    for broken in (vendor[:-1], overlay[:-1], blob[:-1], b"ANDROID!"):
        try:
            list(scan(bytes(broken), {}))
        except ValueError:
            continue
        raise ValueError("accepted a truncated image")
    if STOCK.is_file():
        extract([STOCK], tmp / "stock", "inventory", False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="*", type=Path, help="files or directories (recursive)")
    parser.add_argument("--out", type=Path, default=Path("dtb-extract-out"))
    parser.add_argument("--report-prefix", default="inventory", help="basename for reports and trees")
    parser.add_argument("--no-decompile", action="store_true", help="skip dtc")
    parser.add_argument("--self-test", action="store_true", help="run round-trip tests with dtc")
    args = parser.parse_args()
    try:
        if args.self_test:
            with tempfile.TemporaryDirectory() as tmp:
                self_test(Path(tmp))
            print("PASS: extraction self-test")
        elif args.inputs:
            extract(args.inputs, args.out, args.report_prefix, not args.no_decompile)
        else:
            parser.error("provide at least one input or --self-test")
    except (OSError, ValueError, zlib.error, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
