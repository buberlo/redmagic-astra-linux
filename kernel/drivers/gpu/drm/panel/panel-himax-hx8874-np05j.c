// SPDX-License-Identifier: GPL-2.0-only
/* Himax HX8874 9.06-inch dual-DSI command-mode OLED for RedMagic Astra NP05J */

#include <linux/backlight.h>
#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/of_graph.h>
#include <linux/regulator/consumer.h>

#include <drm/display/drm_dsc.h>
#include <drm/drm_connector.h>
#include <drm/drm_crtc.h>
#include <drm/drm_mipi_dsi.h>
#include <drm/drm_modes.h>
#include <drm/drm_panel.h>

#include <video/mipi_display.h>

#define HX8874_LINK_WIDTH	1200
#define HX8874_HEIGHT		1504

struct hx8874 {
	struct drm_panel panel;
	struct drm_connector *connector;
	struct mipi_dsi_device *dsi[2];
	struct drm_dsc_config dsc;
	struct regulator_bulk_data supplies[3];
	struct gpio_desc *reset_gpio;
	struct backlight_device *backlight;
	/* Serialize brightness writes with panel power transitions. */
	struct mutex bl_lock;
	bool ready;
};

static inline struct hx8874 *to_hx8874(struct drm_panel *panel)
{
	return container_of(panel, struct hx8874, panel);
}

struct hx8874_timing {
	u16 fps;
	u16 hfp;
	u16 hsync;
	u16 hbp;
};

static const struct hx8874_timing hx8874_timings[] = {
	/* Hz, HFP, sync, HBP */
	{  60, 312,   8, 320 },
	{  90, 152, 160,  12 },
	{ 120,  72,   8,  80 },
	{ 144,  32,   8,  40 },
	{ 165,  10,   8,  12 },
};

static void hx8874_fill_mode(struct drm_display_mode *mode, const struct hx8874_timing *t)
{
	/* Overlay 35 gives horizontal timings per link. DRM describes both halves. */
	mode->hdisplay = 2 * HX8874_LINK_WIDTH;
	mode->hsync_start = mode->hdisplay + 2 * t->hfp;
	mode->hsync_end = mode->hsync_start + 2 * t->hsync;
	mode->htotal = mode->hsync_end + 2 * t->hbp;
	mode->vdisplay = HX8874_HEIGHT;
	mode->vsync_start = mode->vdisplay + 56;
	mode->vsync_end = mode->vsync_start + 8;
	mode->vtotal = mode->vsync_end + 8;
	mode->clock = mode->htotal * mode->vtotal * t->fps / 1000;
}

static int hx8874_get_modes(struct drm_panel *panel, struct drm_connector *connector)
{
	struct hx8874 *ctx = to_hx8874(panel);
	struct drm_display_mode *mode;
	unsigned int i;

	ctx->connector = connector;
	connector->display_info.width_mm = 195;
	connector->display_info.height_mm = 123;
	connector->display_info.bpc = ctx->dsc.bits_per_component;

	for (i = 0; i < ARRAY_SIZE(hx8874_timings); i++) {
		mode = drm_mode_create(connector->dev);
		if (!mode)
			return -ENOMEM;

		hx8874_fill_mode(mode, &hx8874_timings[i]);
		mode->type = DRM_MODE_TYPE_DRIVER;
		/* Preserve the overlay's first timing (timing@0, 60 Hz) as preferred. */
		if (!i)
			mode->type |= DRM_MODE_TYPE_PREFERRED;
		drm_mode_set_name(mode);
		drm_mode_probed_add(connector, mode);
	}

	return ARRAY_SIZE(hx8874_timings);
}

static int hx8874_refresh_rate(struct hx8874 *ctx)
{
	struct drm_connector *connector = ctx->connector;
	struct drm_display_mode candidate = {};
	const struct drm_display_mode *mode;
	unsigned int i;

	/* The panel prepare callback doesn't receive the selected mode. */
	if (!connector || !connector->state || !connector->state->crtc)
		return hx8874_timings[0].fps;

	mode = &connector->state->crtc->state->mode;
	for (i = 0; i < ARRAY_SIZE(hx8874_timings); i++) {
		hx8874_fill_mode(&candidate, &hx8874_timings[i]);
		if (drm_mode_match(mode, &candidate,
				   DRM_MODE_MATCH_TIMINGS | DRM_MODE_MATCH_CLOCK))
			return hx8874_timings[i].fps;
	}

	return -EINVAL;
}

/*
 * Send each command to both links before waiting, as on Sharp LQ079L1SX01.
 * With qcom,sync-dual-dsi the MSM host skips the DSI0 write and triggers
 * both links on DSI1. Without it, each link gets its own transfer.
 * TODO(np05j-panel-link-routing): verify command targeting on hardware.
 */
static int hx8874_on(struct hx8874 *ctx, u8 fps)
{
	struct mipi_dsi_device *dsi0 = ctx->dsi[0];
	struct mipi_dsi_device *dsi1 = ctx->dsi[1];
	struct mipi_dsi_multi_context dsi_ctx = {};
	/* The stock generic write includes the vendor prefix and DSC parameters. */
	static const u8 init[] = {
		0x80, 0x90, 0x00, 0x81, 0xe7, 0x03, 0x00, 0x00, 0x00, 0x0a,
		0x11, 0x00, 0x00, 0xab, 0x30, 0x80, 0x05, 0xe0, 0x09, 0x60,
		0x00, 0x04, 0x04, 0xb0, 0x04, 0xb0, 0x02, 0x00, 0x03, 0x58,
		0x00, 0x20, 0x00, 0x72, 0x00, 0x10, 0x00, 0x0c, 0x20, 0x00,
		0x0b, 0x71, 0x18, 0x00, 0x10, 0xf0, 0x07, 0x10, 0x20, 0x00,
		0x00, 0x0f, 0x0f, 0x33, 0x0e, 0x1c, 0x2a, 0x38, 0x46, 0x54,
		0x62, 0x69, 0x70, 0x77, 0x79, 0x7b, 0x7d, 0x7e, 0x02, 0x02,
		0x22, 0x00, 0x2a, 0x40, 0x2a, 0xbe, 0x3a, 0xfc, 0x3a, 0xfa,
		0x3a, 0xf8, 0x3b, 0x38, 0x3b, 0x78, 0x3b, 0xb6, 0x4b, 0xf6,
		0x4c, 0x34, 0x4c, 0x74, 0x5c, 0x74, 0x8c, 0xf4, 0x00, 0x00,
		0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
	};
	const u8 refresh[] = { 0x80, 0x94, 0x00, 0x80, 0xe7, fps, 0x00, 0x01, 0x00 };

	mipi_dsi_dual(mipi_dsi_generic_write_multi, &dsi_ctx, dsi0, dsi1, init, sizeof(init));
	mipi_dsi_dual(mipi_dsi_dcs_exit_sleep_mode_multi, &dsi_ctx, dsi0, dsi1);
	mipi_dsi_msleep(&dsi_ctx, 240);
	mipi_dsi_dual_dcs_write_seq_multi(&dsi_ctx, dsi0, dsi1,
					  MIPI_DCS_SET_DISPLAY_BRIGHTNESS, 0x00, 0x00);
	mipi_dsi_msleep(&dsi_ctx, 150);
	mipi_dsi_dual(mipi_dsi_dcs_set_column_address_multi, &dsi_ctx, dsi0, dsi1,
		      0, HX8874_LINK_WIDTH - 1);
	mipi_dsi_dual(mipi_dsi_dcs_set_page_address_multi, &dsi_ctx, dsi0, dsi1,
		      0, HX8874_HEIGHT - 1);
	mipi_dsi_dual(mipi_dsi_dcs_set_display_on_multi, &dsi_ctx, dsi0, dsi1);

	mipi_dsi_dual_generic_write_seq_multi(&dsi_ctx, dsi0, dsi1,
					      0x80, 0x8c, 0x00, 0x80, 0xe7, 0xc8, 0x14, 0x01, 0x00);
	mipi_dsi_dual_generic_write_seq_multi(&dsi_ctx, dsi0, dsi1,
					      0x80, 0x8c, 0x00, 0x80, 0xe7, 0x00, 0x00, 0x00, 0x00);
	mipi_dsi_dual_generic_write_multi(&dsi_ctx, dsi0, dsi1, refresh, sizeof(refresh));
	mipi_dsi_dual_generic_write_seq_multi(&dsi_ctx, dsi0, dsi1,
					      0x80, 0x78, 0x00, 0xac, 0xe7, 0x3c, 0x78, 0x82, 0x90);

	return dsi_ctx.accum_err;
}

static void hx8874_power_off(struct hx8874 *ctx)
{
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	regulator_bulk_disable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
}

static int hx8874_prepare(struct drm_panel *panel)
{
	struct hx8874 *ctx = to_hx8874(panel);
	int fps, ret;

	fps = hx8874_refresh_rate(ctx);
	if (fps < 0)
		return fps;

	ret = regulator_bulk_enable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
	if (ret)
		return ret;

	/* The stock GPIO is active high, so these are the physical levels. */
	gpiod_set_value_cansleep(ctx->reset_gpio, 1);
	fsleep(10000);
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	fsleep(10000);
	gpiod_set_value_cansleep(ctx->reset_gpio, 1);
	fsleep(10000);

	ret = hx8874_on(ctx, fps);
	if (ret) {
		hx8874_power_off(ctx);
		return ret;
	}

	guard(mutex)(&ctx->bl_lock);
	ctx->ready = true;
	return 0;
}

static int hx8874_unprepare(struct drm_panel *panel)
{
	struct hx8874 *ctx = to_hx8874(panel);
	struct mipi_dsi_device *dsi0 = ctx->dsi[0];
	struct mipi_dsi_device *dsi1 = ctx->dsi[1];
	struct mipi_dsi_multi_context dsi_ctx = {};

	scoped_guard(mutex, &ctx->bl_lock)
		ctx->ready = false;

	/*
	 * Stock 28 00 and 10 00 are type 0x05. DSI supplies the zero pad
	 * byte automatically. Passing a parameter would select type 0x15.
	 */
	mipi_dsi_dual(mipi_dsi_dcs_set_display_off_multi, &dsi_ctx, dsi0, dsi1);
	mipi_dsi_msleep(&dsi_ctx, 100);
	mipi_dsi_dual(mipi_dsi_dcs_enter_sleep_mode_multi, &dsi_ctx, dsi0, dsi1);
	mipi_dsi_msleep(&dsi_ctx, 100);

	hx8874_power_off(ctx);
	return 0;
}

static int hx8874_enable(struct drm_panel *panel)
{
	return backlight_enable(to_hx8874(panel)->backlight);
}

static int hx8874_disable(struct drm_panel *panel)
{
	int ret;

	ret = backlight_disable(to_hx8874(panel)->backlight);
	if (ret)
		dev_err(panel->dev, "Failed to blank backlight: %d\n", ret);

	return 0;
}

static const struct drm_panel_funcs hx8874_panel_funcs = {
	.prepare = hx8874_prepare,
	.enable = hx8874_enable,
	.disable = hx8874_disable,
	.unprepare = hx8874_unprepare,
	.get_modes = hx8874_get_modes,
};

static int hx8874_bl_update_status(struct backlight_device *bl)
{
	struct hx8874 *ctx = bl_get_data(bl);
	struct mipi_dsi_multi_context dsi_ctx = {};
	u16 brightness = backlight_get_brightness(bl);
	const u8 cmd[] = { MIPI_DCS_SET_DISPLAY_BRIGHTNESS, brightness >> 8, brightness & 0xff };

	guard(mutex)(&ctx->bl_lock);
	if (!ctx->ready)
		return 0;

	mipi_dsi_dual_dcs_write_buffer_multi(&dsi_ctx, ctx->dsi[0], ctx->dsi[1],
					     cmd, sizeof(cmd));
	return dsi_ctx.accum_err;
}

static const struct backlight_ops hx8874_bl_ops = {
	.update_status = hx8874_bl_update_status,
};

static int hx8874_probe(struct mipi_dsi_device *dsi)
{
	const struct mipi_dsi_device_info info = { .type = "dsi-secondary" };
	const struct backlight_properties props = {
		.type = BACKLIGHT_RAW,
		.power = BACKLIGHT_POWER_OFF,
		.brightness = 0x03ff, /* Stock restore-bl-commands: 51 03 ff */
		.max_brightness = 0xfff,
	};
	struct device *dev = &dsi->dev;
	struct mipi_dsi_host *host;
	struct device_node *node;
	struct hx8874 *ctx;
	unsigned int i;
	int ret;

	ctx = devm_drm_panel_alloc(dev, struct hx8874, panel, &hx8874_panel_funcs,
				   DRM_MODE_CONNECTOR_DSI);
	if (IS_ERR(ctx))
		return PTR_ERR(ctx);

	ctx->panel.prepare_prev_first = true;
	ctx->supplies[0].supply = "vddio";
	ctx->supplies[1].supply = "vci";
	ctx->supplies[2].supply = "vdd";
	ret = devm_regulator_bulk_get(dev, ARRAY_SIZE(ctx->supplies), ctx->supplies);
	if (ret)
		return dev_err_probe(dev, ret, "Failed to get supplies\n");

	ctx->reset_gpio = devm_gpiod_get(dev, "reset", GPIOD_OUT_LOW);
	if (IS_ERR(ctx->reset_gpio))
		return dev_err_probe(dev, PTR_ERR(ctx->reset_gpio), "Failed to get reset GPIO\n");

	node = of_graph_get_remote_node(dev->of_node, 1, -1);
	if (!node)
		return dev_err_probe(dev, -ENODEV, "Missing secondary DSI endpoint\n");

	host = of_find_mipi_dsi_host_by_node(node);
	of_node_put(node);
	if (!host)
		return dev_err_probe(dev, -EPROBE_DEFER, "Waiting for secondary DSI host\n");

	ctx->dsi[0] = dsi;
	ctx->dsi[1] = devm_mipi_dsi_device_register_full(dev, host, &info);
	if (IS_ERR(ctx->dsi[1]))
		return dev_err_probe(dev, PTR_ERR(ctx->dsi[1]),
				     "Failed to register secondary DSI device\n");

	ctx->dsc.dsc_version_major = 1;
	ctx->dsc.dsc_version_minor = 1;
	ctx->dsc.bits_per_pixel = 8 << 4;
	ctx->dsc.bits_per_component = 10;
	ctx->dsc.slice_width = HX8874_LINK_WIDTH;
	ctx->dsc.slice_height = 4;
	ctx->dsc.slice_count = 1; /* One slice per link and per packet */
	ctx->dsc.block_pred_enable = true;

	mutex_init(&ctx->bl_lock);
	ctx->backlight = devm_backlight_device_register(dev, dev_name(dev), dev, ctx,
							&hx8874_bl_ops, &props);
	if (IS_ERR(ctx->backlight))
		return dev_err_probe(dev, PTR_ERR(ctx->backlight),
				     "Failed to register backlight\n");

	ret = devm_drm_panel_add(dev, &ctx->panel);
	if (ret)
		return ret;

	for (i = 0; i < ARRAY_SIZE(ctx->dsi); i++) {
		ctx->dsi[i]->lanes = 4;
		ctx->dsi[i]->format = MIPI_DSI_FMT_RGB101010;
		ctx->dsi[i]->mode_flags = MIPI_DSI_MODE_LPM;
		ctx->dsi[i]->dsc = &ctx->dsc;

		ret = devm_mipi_dsi_attach(dev, ctx->dsi[i]);
		if (ret)
			return dev_err_probe(dev, ret, "Failed to attach DSI link %u\n", i);
	}

	return 0;
}

static const struct of_device_id hx8874_of_match[] = {
	{ .compatible = "himax,hx8874-np05j" },
	{ }
};
MODULE_DEVICE_TABLE(of, hx8874_of_match);

static struct mipi_dsi_driver hx8874_driver = {
	.probe = hx8874_probe,
	.driver = {
		.name = "panel-himax-hx8874-np05j",
		.of_match_table = hx8874_of_match,
	},
};
module_mipi_dsi_driver(hx8874_driver);

MODULE_DESCRIPTION("Himax HX8874 dual-DSI OLED panel for RedMagic Astra NP05J");
MODULE_LICENSE("GPL");
