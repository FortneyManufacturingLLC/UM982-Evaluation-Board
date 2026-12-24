#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Playwright smoke and screenshot regression tests for the UM982 viewer."""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HTML = ROOT / "docs" / "index.html"


def launch_browser(pw):
    sys.path.insert(0, str(ROOT / "tools"))
    from capture_viewer_snapshots import launch_chromium
    return launch_chromium(pw)


def wait_ready(page):
    page.wait_for_function("window.FortneyViewer && window.FortneyViewer.state")
    page.wait_for_timeout(850)


def state(page):
    return page.evaluate("window.FortneyViewer.state()")


def set_control(page, cid, value):
    page.evaluate("([id, value]) => window.FortneyViewer.setControl(id, value)", [cid, value])
    page.wait_for_timeout(120)


def image_diff(a_bytes, b_bytes):
    from PIL import Image, ImageChops, ImageStat
    a = Image.open(io.BytesIO(a_bytes)).convert("L")
    b = Image.open(io.BytesIO(b_bytes)).convert("L")
    if a.size != b.size:
        b = b.resize(a.size)
    w = 360
    h = max(1, round(a.height * w / a.width))
    a = a.resize((w, h))
    b = b.resize((w, h))
    diff = ImageChops.difference(a, b)
    stat = ImageStat.Stat(diff)
    return stat.mean[0] / 255.0


def main():
    ap = argparse.ArgumentParser(description="Test the built UM982 viewer")
    ap.add_argument("--html", default=str(DEFAULT_HTML))
    ap.add_argument("--screenshots-dir", default="", help="optional directory for current screenshots")
    ap.add_argument("--baseline-dir", default="", help="optional baseline image directory")
    ap.add_argument("--update-baselines", action="store_true", help="write current screenshots as baselines")
    ap.add_argument("--threshold", type=float, default=0.08, help="max normalized mean screenshot difference")
    args = ap.parse_args()

    from playwright.sync_api import sync_playwright

    html = Path(args.html).resolve()
    if not html.is_file():
        raise SystemExit(f"missing viewer HTML: {html}")
    url = html.as_uri()
    shots_dir = Path(args.screenshots_dir).resolve() if args.screenshots_dir else None
    base_dir = Path(args.baseline_dir).resolve() if args.baseline_dir else None
    if shots_dir:
        shots_dir.mkdir(parents=True, exist_ok=True)
    if base_dir:
        base_dir.mkdir(parents=True, exist_ok=True)
    failures = []

    def check(cond, msg):
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            failures.append(msg)

    with sync_playwright() as pw:
        browser = launch_browser(pw)
        try:
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
            page.on("console", lambda msg: errors.append(f"console: {msg.text}") if msg.type == "error" else None)
            page.goto(url, wait_until="load")
            wait_ready(page)

            check(not page.locator("#err").inner_text().strip(), "viewer has no error overlay")
            views = page.locator(".vbtn").all_inner_texts()
            check([v.upper() for v in views] == ["3/4 TOP", "3/4 BOTTOM", "TOP", "FRONT", "SIDE"],
                  f"camera presets present: {views}")
            check("3/4 Top" in page.locator("#viewbar").inner_text() or
                  page.locator(".vbtn.active").inner_text().upper() == "3/4 TOP", "3/4 Top is active initially")
            check(page.locator(".config-panel").count() == 2, "both configurator panels rendered")
            check(page.locator(".preset-btn").count() == 4, "four quick presets rendered")
            check("compatible" in page.locator("#statusBox").inner_text().lower(), "default configuration is compatible")
            check(page.get_by_role("switch", name="Eval board", exact=True).get_attribute("aria-checked") == "true",
                  "Eval board canvas toggle starts on")
            check(page.get_by_role("switch", name="Carrier", exact=True).get_attribute("aria-checked") == "true",
                  "Carrier canvas toggle starts on")

            # Compatibility checks + preset reset.
            set_control(page, "interface", "holes_2x10")
            check("cannot accept" in page.locator("#statusBox").inner_text(),
                  "incompatible J6 pin/interface combination shows an error")
            check("c_interface=holes_2x10" in page.url, "non-default control is reflected in the share URL")
            page.get_by_role("button", name="Full eval + female header").click()
            page.wait_for_timeout(180)
            check("compatible" in page.locator("#statusBox").inner_text().lower(),
                  "preset clears the compatibility error")
            check(state(page)["controls"]["interface"] == "female_2x14", "preset applies carrier interface")

            # Presets.
            page.get_by_role("button", name="Direct-solder minimal").click()
            page.wait_for_timeout(150)
            st = state(page)
            check(st["controls"]["interface"] == "holes_2x14" and "compatible" in page.locator("#statusBox").inner_text().lower(),
                  "direct-solder preset applies and remains compatible")
            page.get_by_role("button", name="Bare carrier").click()
            page.wait_for_timeout(150)
            check(state(page)["controls"]["show_board"] is False and
                  page.get_by_role("switch", name="Eval board", exact=True).get_attribute("aria-checked") == "false",
                  "bare-carrier preset hides evaluation board and syncs canvas toggle")
            page.get_by_role("button", name="Full eval + female header").click()
            page.wait_for_timeout(180)

            # Linked debug options: auto-select headers and the matching carrier debug option.
            set_control(page, "dbg_ports", True)
            st = state(page)["controls"]
            check(st["dbg_ports"] and st["debug_iface"] == "standoff",
                  "debug headers auto-select carrier sockets for a female interface")
            set_control(page, "interface", "holes_2x14")
            set_control(page, "debug_iface", "none")
            st = state(page)["controls"]
            check(st["debug_iface"] == "hole",
                  "direct-solder debug headers auto-select pass-through holes")
            set_control(page, "dbg_ports", False)
            st = state(page)["controls"]
            check(not st["dbg_ports"] and st["debug_iface"] == "none",
                  "removing debug headers clears the carrier debug option")
            set_control(page, "debug_iface", "hole")
            st = state(page)["controls"]
            check(st["dbg_ports"] and st["debug_iface"] == "hole",
                  "selecting carrier debug holes auto-enables evaluation-board debug headers")
            page.get_by_role("button", name="Full eval + female header").click()
            page.wait_for_timeout(150)

            # Canvas toggles.
            page.get_by_role("switch", name="Eval board", exact=True).click()
            page.wait_for_timeout(150)
            check(page.locator("#ctl_show_board").is_checked() is False, "canvas Eval board toggle syncs hidden control")
            page.get_by_role("switch", name="Eval board", exact=True).click()
            page.wait_for_timeout(150)

            # Explode slider.
            page.locator("#explodeRange").fill("100")
            page.locator("#explodeRange").dispatch_event("input")
            page.wait_for_timeout(180)
            check(abs(state(page)["explode"] - 100) < 0.01 and "x=100" in page.url, "explode slider updates state and URL")
            page.locator("#explodeRange").fill("0")
            page.locator("#explodeRange").dispatch_event("input")
            page.wait_for_timeout(120)

            # Component inspector via real canvas click (search around U1's default position).
            picked = None
            for y in range(390, 511, 15):
                for x in range(780, 941, 15):
                    page.mouse.click(x, y)
                    page.wait_for_timeout(35)
                    if not page.locator("#inspector").is_hidden():
                        txt = page.locator("#inspector").inner_text()
                        if txt.startswith("U1"):
                            picked = (x, y, txt)
                            break
                if picked:
                    break
            check(picked is not None, "clicking U1 opens the component/BOM inspector")
            if picked:
                check("UM982_LGA48" in picked[2] and "Top" in picked[2], "inspector shows footprint and assembly side")
                check(not page.locator("#pickMarker").is_hidden(), "selection marker is visible")
                page.get_by_role("button", name="Close", exact=True).first.click()
                page.wait_for_timeout(100)
                check(page.locator("#inspector").is_hidden(), "inspector closes")

            # Reloadable share URL.
            set_control(page, "interface", "holes_2x10")
            set_control(page, "pps_j1", True)
            shared_url = page.url
            page2 = ctx.new_page()
            page2.goto(shared_url, wait_until="load")
            wait_ready(page2)
            st2 = state(page2)
            check(st2["controls"]["interface"] == "holes_2x10" and st2["controls"]["pps_j1"] is True,
                  "share URL restores control configuration on reload")
            check("cannot accept" in page2.locator("#statusBox").inner_text(), "share URL restores compatibility status")
            page2.close()
            page.get_by_role("button", name="Full eval + female header").click()
            page.wait_for_timeout(150)

            # Exports: tray, generated starter board, PNG.
            page.get_by_role("button", name="More", exact=True).click()
            page.wait_for_timeout(120)
            check(page.locator("#actionTray").is_visible(), "export tray opens from sticky footer")
            with page.expect_download(timeout=15000) as dl_info:
                page.get_by_role("button", name="Carrier starter board (.kicad_pcb)").click()
            dl = dl_info.value
            pcb_bytes = Path(dl.path()).read_bytes()
            check(dl.suggested_filename.endswith(".kicad_pcb") and pcb_bytes.startswith(b"(kicad_pcb"),
                  f"starter board downloads as valid KiCad text: {dl.suggested_filename}")
            check(b"(footprint" in pcb_bytes and b"Edge.Cuts" in pcb_bytes and b"UM982EB-CAR-" in pcb_bytes,
                  "starter board embeds selected footprint and carrier outline")
            page.get_by_role("button", name="More", exact=True).click()
            page.wait_for_timeout(100)
            with page.expect_download(timeout=15000) as png_info:
                page.get_by_role("button", name="PNG", exact=True).click()
            png = png_info.value
            png_bytes = Path(png.path()).read_bytes()
            ok_png = png_bytes.startswith(b"\x89PNG\r\n\x1a\n") and len(png_bytes) > 20000
            check(ok_png, f"PNG snapshot downloads ({len(png_bytes)} bytes)")
            if ok_png:
                from PIL import Image
                im = Image.open(io.BytesIO(png_bytes))
                check(im.width >= 1000 and im.height >= 600, f"PNG snapshot resolution {im.width}x{im.height}")
            check(not errors, "no console or page errors during interactions" + (f": {errors}" if errors else ""))
            ctx.close()

            # Deterministic screenshots for visual review / diffs.
            def shot(name, capture_fn, viewport=(1440, 900)):
                c = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]})
                p = c.new_page()
                errs = []
                p.on("pageerror", lambda exc: errs.append(str(exc)))
                p.goto(url, wait_until="load")
                wait_ready(p)
                capture_fn(p)
                p.wait_for_timeout(250)
                data = p.screenshot()
                c.close()
                check(not errs, f"screenshot {name} has no page errors")
                if shots_dir:
                    (shots_dir / name).write_bytes(data)
                if base_dir:
                    target = base_dir / name
                    if args.update_baselines:
                        target.write_bytes(data)
                        print("BASELINE", name, f"({len(data)} bytes)")
                    elif target.is_file():
                        diff = image_diff(data, target.read_bytes())
                        check(diff <= args.threshold, f"screenshot diff {name}: {diff:.4f} <= {args.threshold:.2f}")
                    else:
                        check(False, f"missing screenshot baseline {target}")

            def shot_default(p):
                p.wait_for_timeout(400)

            def shot_exploded(p):
                p.get_by_role("button", name="Full eval + female header").click()
                p.wait_for_timeout(120)
                p.locator("#explodeRange").fill("100")
                p.locator("#explodeRange").dispatch_event("input")
                p.wait_for_timeout(200)

            def shot_inspector(p):
                # U1 is centred in the open canvas for the default 3/4 Top view.
                p.mouse.click(855, 440)
                p.wait_for_timeout(250)
                if p.locator("#inspector").is_hidden():
                    for yy in range(400, 501, 20):
                        for xx in range(800, 921, 20):
                            p.mouse.click(xx, yy)
                            p.wait_for_timeout(30)
                            if not p.locator("#inspector").is_hidden():
                                break
                        if not p.locator("#inspector").is_hidden():
                            break
                p.wait_for_timeout(150)

            shot("desktop-default.png", shot_default)
            shot("desktop-exploded.png", shot_exploded)
            shot("desktop-inspector.png", shot_inspector)
            shot("mobile-default.png", shot_default, viewport=(390, 844))
        finally:
            browser.close()

    if failures:
        print("\nFAILED:")
        for f in failures:
            print(" -", f)
        raise SystemExit(1)
    print("\nAll viewer checks passed.")


if __name__ == "__main__":
    main()
