#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Capture README snapshots from the built viewer at the standard camera views.

Every snapshot uses the viewer's ``3/4 Top`` or ``3/4 Bottom`` camera presets, so
README images stay consistent with the interactive viewer.  Requires Playwright
with a Chromium build available (``pip install playwright`` and
``playwright install chromium``).
"""
from __future__ import annotations

import argparse
import glob
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HTML = ROOT / "docs" / "index.html"
DEFAULT_IMAGES = ROOT / "images"

BOARD_VIEWPORT = {"width": 2200, "height": 1400}
UI_VIEWPORT = {"width": 1440, "height": 900}

# All use the same standard viewer presets (3/4 Top or 3/4 Bottom).
SHOTS = [
    dict(
        name="3d_top.png", viewport=BOARD_VIEWPORT, board_only=True, view="3/4 Top",
        controls={"show_board": True, "show_carrier": False, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "female_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
    dict(
        name="3d_bottom.png", viewport=BOARD_VIEWPORT, board_only=True, view="3/4 Bottom",
        controls={"show_board": True, "show_carrier": False, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "female_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
    dict(
        name="carrier_footprint_3d.png", viewport=BOARD_VIEWPORT, board_only=True, view="3/4 Top",
        controls={"show_board": False, "show_carrier": True, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "female_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
    dict(
        name="carrier_mounted_3d.png", viewport=BOARD_VIEWPORT, board_only=True, view="3/4 Top",
        controls={"show_board": True, "show_carrier": True, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "female_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
    dict(
        name="carrier_direct_solder_3d.png", viewport=BOARD_VIEWPORT, board_only=True, view="3/4 Top",
        controls={"show_board": False, "show_carrier": True, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "holes_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
    dict(
        name="interactive-viewer.png", viewport=UI_VIEWPORT, board_only=False, view="3/4 Top",
        controls={"show_board": True, "show_carrier": True, "j6_pins": "2x14",
                  "pps_j1": False, "pps_j2": False, "dbg_ports": False,
                  "interface": "female_2x14", "outer": "standoff",
                  "inner": "hole", "medium": "hole", "debug_iface": "none"},
    ),
]


def find_chromium_executable():
    """Fallback executable if Playwright's bundled browser revision is unavailable."""
    for pattern in (
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright", "chromium-*",
                     "chrome-win64", "chrome.exe"),
        os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright", "chromium-*",
                     "chrome-linux*", "chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        hits = sorted(glob.glob(pattern), reverse=True)
        if hits:
            return hits[0]
    return None


def launch_chromium(pw):
    args = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]
    try:
        return pw.chromium.launch(headless=True, args=args)
    except Exception as exc:
        exe = find_chromium_executable()
        if not exe:
            raise exc
        return pw.chromium.launch(headless=True, args=args, executable_path=exe)


def set_controls(page, controls):
    page.evaluate(
        """(controls) => {
          for (const [id, value] of Object.entries(controls)) {
            const el = document.getElementById('ctl_' + id);
            if (!el) throw new Error('missing control ' + id);
            if (el.type === 'checkbox') el.checked = !!value;
            else el.value = String(value);
            el.dispatchEvent(new Event('change', { bubbles: true }));
          }
          const side = document.querySelector('.side-body');
          if (side) side.scrollTop = 0;
        }""",
        controls,
    )
    page.wait_for_timeout(180)


def click_view(page, label):
    page.get_by_role("button", name=label, exact=True).click()
    page.wait_for_timeout(300)


def main():
    ap = argparse.ArgumentParser(description="Capture UM982 viewer README snapshots")
    ap.add_argument("--html", default=str(DEFAULT_HTML), help="built viewer HTML")
    ap.add_argument("--images-dir", default=str(DEFAULT_IMAGES), help="output image directory")
    ap.add_argument("--only", default="", help="optional comma-separated snapshot names")
    args = ap.parse_args()

    from playwright.sync_api import sync_playwright

    html = Path(args.html).resolve()
    out_dir = Path(args.images_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    if not only:
        # README product renders come from KiCad 9's raytracer; by default only refresh
        # the interactive configurator screenshot. Pass --only <names> for viewer-only
        # board/carrier fallbacks.
        only = {"interactive-viewer"}
    url = html.as_uri()

    errors = []
    with sync_playwright() as pw:
        browser = launch_chromium(pw)
        for shot in SHOTS:
            if only and Path(shot["name"]).stem not in only and shot["name"] not in only:
                continue
            context = browser.new_context(viewport=shot["viewport"], device_scale_factor=1)
            page = context.new_page()
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(url, wait_until="load")
            page.wait_for_function("window.FortneyViewer && window.FortneyViewer.state")
            page.wait_for_timeout(900)  # allow embedded textures to decode
            set_controls(page, shot["controls"])
            click_view(page, shot["view"])
            if shot["board_only"]:
                page.evaluate(
                    """() => {
                      const canvas = document.getElementById('canvas');
                      for (let i = 0; i < 3; i++) {
                        canvas.dispatchEvent(new WheelEvent('wheel', {
                          deltaY: -120, bubbles: true, cancelable: true
                        }));
                      }
                      const side = document.getElementById('side');
                      if (side) side.style.display = 'none';
                      window.dispatchEvent(new Event('resize'));
                    }"""
                )
                page.wait_for_timeout(450)
            else:
                page.evaluate(
                    """() => {
                      const side = document.getElementById('side');
                      if (side) side.style.display = '';
                      document.querySelector('.side-body').scrollTop = 0;
                      window.dispatchEvent(new Event('resize'));
                    }"""
                )
                page.wait_for_timeout(300)
            err = page.locator("#err").inner_text().strip()
            if err:
                errors.append(f"{shot['name']}: {err}")
            out = out_dir / shot["name"]
            page.screenshot(path=str(out), full_page=False)
            print("wrote", out.relative_to(ROOT), f"{shot['viewport']['width']}x{shot['viewport']['height']}")
            context.close()
        browser.close()

    if errors:
        raise SystemExit("viewer errors during snapshots:\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    main()
