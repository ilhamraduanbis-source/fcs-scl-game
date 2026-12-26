#!/usr/bin/env python3
"""Playwright E2E browser verification for the P0 Counterexample prototype."""

import os
import pathlib
import sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML_URL = (ROOT / "index.html").as_uri()
SHOT_DIR = ROOT / "docs" / "p0-screenshots"
SHOT_DIR.mkdir(parents=True, exist_ok=True)


def check_no_overflow(page, label):
    metrics = page.evaluate("""() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1
    })""")
    assert not metrics["overflowX"], f"Horizontal overflow on {label}: {metrics}"


def cell_index(coord: str) -> int:
    col = "ABCD".index(coord[0])
    row = int(coord[1]) - 1
    return row * 4 + col


def tap_tray_piece(page, piece: str):
    token = page.locator(f'.tray-slot-btn[data-tray-piece="{piece}"] .token')
    token.click()


def tap_cell(page, coord: str):
    page.locator(f'.cell[data-cell="{cell_index(coord)}"]').click()


def move_piece_on_board(page, from_coord: str, to_coord: str):
    tok = page.locator(f'.cell[data-cell="{cell_index(from_coord)}"] .token')
    tok.click()
    tap_cell(page, to_coord)


def place_all(page, mapping: dict):
    for piece, coord in mapping.items():
        tap_tray_piece(page, piece)
        tap_cell(page, coord)


def drag_tray_to_cell(page, piece: str, coord: str):
    src = page.locator(f'.tray-slot-btn[data-tray-piece="{piece}"] .token').bounding_box()
    dst = page.locator(f'.cell[data-cell="{cell_index(coord)}"]').bounding_box()
    assert src and dst, "Bounding box missing for drag test"
    sx, sy = src["x"] + src["width"] / 2, src["y"] + src["height"] / 2
    dx, dy = dst["x"] + dst["width"] / 2, dst["y"] + dst["height"] / 2
    page.mouse.move(sx, sy)
    page.mouse.down()
    page.mouse.move((sx + dx) / 2, (sy + dy) / 2, steps=6)
    page.mouse.move(dx, dy, steps=6)
    page.mouse.up()


def run():
    console_errors = []
    page_errors = []
    external_requests = []

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------- PHONE (390x844) FULL FLOW ----------
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        page = ctx.new_page()
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("request", lambda req: external_requests.append(req.url) if not req.url.startswith("file://") and not req.url.startswith("data:") else None)

        page.goto(HTML_URL)
        page.wait_for_load_state("domcontentloaded")
        check_no_overflow(page, "phone-entry")
        page.screenshot(path=str(SHOT_DIR / "phone-entry.png"), full_page=False)

        # 1-tap start -> Warm-up
        page.locator("#btn-start").click()
        assert page.locator("#entry-overlay").is_hidden()
        assert page.evaluate("() => window.__P0_DEBUG__.getLevelId()") == "warmup"
        check_no_overflow(page, "phone-warmup")
        page.screenshot(path=str(SHOT_DIR / "phone-warmup.png"), full_page=True)

        # Warm-up repeated selection check (tap A -> select, tap A again -> deselect, tap A -> select, place B2)
        tap_tray_piece(page, "A")
        assert page.locator('.tray-slot-btn[data-tray-piece="A"]').evaluate("el => el.classList.contains('is-selected')")
        tap_tray_piece(page, "A")
        assert not page.locator('.tray-slot-btn[data-tray-piece="A"]').evaluate("el => el.classList.contains('is-selected')")
        tap_tray_piece(page, "A")
        tap_cell(page, "B2")
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard().A") == cell_index("B2")

        # Move A from B2 to C2 (warm-up step 2 -> complete!)
        move_piece_on_board(page, "B2", "C2")
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard().A") == cell_index("C2")
        assert page.evaluate("() => window.__P0_DEBUG__.getCompleted().warmup") is True
        assert "Ready to play" in page.locator("#result-slot").inner_text()

        # Enter Puzzle 1
        page.locator("#btn-next-after-warmup").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getLevelId()") == "puzzle-1"

        # Test incomplete board rejected
        page.locator("#btn-test").click()
        assert "Place all pieces first" in page.locator("#result-slot").inner_text()

        # Invalid rule configuration rejected
        place_all(page, {"A": "B2", "B": "A1", "C": "C3"})
        page.locator("#btn-test").click()
        assert "Not a valid counterexample yet" in page.locator("#result-slot").inner_text()
        assert "Corners are A1, D1, A4, or D4." in page.locator("#premises-list").inner_text()

        # Undo check
        page.locator("#btn-undo").click()
        assert "C" not in page.evaluate("() => window.__P0_DEBUG__.getBoard()")
        # Reset check (and undo after reset restores!)
        page.locator("#btn-reset").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard()") == {}
        page.locator("#btn-undo").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard().A") == cell_index("B2")
        page.locator("#btn-reset").click()

        # Puzzle 1 Trap (all rules true, claim STILL true)
        place_all(page, {"A": "A1", "B": "B2", "C": "A2"})
        page.locator("#btn-test").click()
        assert "Almost — claim still holds" in page.locator("#result-slot").inner_text()
        assert "still holds" in page.locator("#claim-list").inner_text()
        check_no_overflow(page, "phone-puzzle1-trap")
        page.screenshot(path=str(SHOT_DIR / "phone-puzzle1-trap.png"), full_page=True)

        # Puzzle 1 Valid Counterexample #1
        move_piece_on_board(page, "A1", "D1")
        move_piece_on_board(page, "B2", "B3")
        move_piece_on_board(page, "A2", "D3")
        page.locator("#btn-test").click()
        assert "Counterexample found!" in page.locator("#result-slot").inner_text()
        assert page.evaluate("() => window.__P0_DEBUG__.getCompleted()['puzzle-1']") is True

        # Reset Puzzle 1 and confirm completion badge survives!
        page.locator("#btn-reset").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard()") == {}
        assert page.evaluate("() => window.__P0_DEBUG__.getCompleted()['puzzle-1']") is True
        assert "1 / 3 solved" in page.locator("#progress-readout").inner_text()

        # Puzzle 1 Alternative Valid Counterexample #2
        place_all(page, {"A": "D4", "B": "C3", "C": "D3"})
        page.locator("#btn-test").click()
        assert "Counterexample found!" in page.locator("#result-slot").inner_text()

        # Move to Puzzle 2 (Adjacency — The Loop)
        page.locator("#btn-next-puzzle").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getLevelId()") == "puzzle-2"

        # Verify pointer drag-and-drop works!
        drag_tray_to_cell(page, "A", "B2")
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard().A") == cell_index("B2"), "Drag-and-drop failed for A -> B2"

        # Trap: straight line A:B2 B:B1 C:C1 D:D1
        place_all(page, {"B": "B1", "C": "C1", "D": "D1"})
        page.locator("#btn-test").click()
        assert "Almost — claim still holds" in page.locator("#result-slot").inner_text()

        # Loop counterexample: A:B2 B:B1 C:A1 D:A2
        move_piece_on_board(page, "C1", "A1")
        move_piece_on_board(page, "D1", "A2")
        page.locator("#btn-test").click()
        assert "Counterexample found!" in page.locator("#result-slot").inner_text()
        assert page.evaluate("() => window.__P0_DEBUG__.getCompleted()['puzzle-2']") is True
        check_no_overflow(page, "phone-puzzle2-solved")
        page.screenshot(path=str(SHOT_DIR / "phone-puzzle2-solved.png"), full_page=True)

        # Move to Puzzle 3 (Groups — Crossing Over)
        page.locator("#btn-next-puzzle").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getLevelId()") == "puzzle-3"

        # Trap: A:B2 B:B1 C:C1 D:D1
        place_all(page, {"A": "B2", "B": "B1", "C": "C1", "D": "D1"})
        page.locator("#btn-test").click()
        assert "Almost — claim still holds" in page.locator("#result-slot").inner_text()

        # Valid counterexample: move D from D1 to C2 (inner 2x2!)
        move_piece_on_board(page, "D1", "C2")
        page.locator("#btn-test").click()
        assert "Counterexample found!" in page.locator("#result-slot").inner_text()
        assert "3 / 3 solved" in page.locator("#progress-readout").inner_text()
        check_no_overflow(page, "phone-puzzle3-solved")
        page.screenshot(path=str(SHOT_DIR / "phone-puzzle3-solved.png"), full_page=True)

        # Return piece to tray via tap-tray
        page.locator(f'.cell[data-cell="{cell_index("C2")}"] .token').click()
        page.locator("#piece-tray").click()
        assert "D" not in page.evaluate("() => window.__P0_DEBUG__.getBoard()")
        page.locator("#btn-undo").click()
        assert page.evaluate("() => window.__P0_DEBUG__.getBoard().D") == cell_index("C2")
        ctx.close()

        # ---------- NARROW PHONE (360x740) ----------
        ctx_narrow = browser.new_context(viewport={"width": 360, "height": 740}, device_scale_factor=2, has_touch=True)
        pn = ctx_narrow.new_page()
        pn.goto(HTML_URL)
        pn.locator("#btn-start").click()
        pn.locator("#nav-puzzle-2").click()
        check_no_overflow(pn, "narrow-phone-360-puzzle2")
        ctx_narrow.close()

        # ---------- TABLET (768x1024) + KEYBOARD ----------
        ctx_tab = browser.new_context(viewport={"width": 768, "height": 1024}, device_scale_factor=2)
        pt = ctx_tab.new_page()
        pt.goto(HTML_URL)
        pt.locator("#btn-start").click()
        pt.locator("#nav-puzzle-3").click()
        place_all(pt, {"A": "B2", "B": "B1", "C": "C1", "D": "C2"})
        pt.locator("#btn-test").click()
        assert "Counterexample found!" in pt.locator("#result-slot").inner_text()
        check_no_overflow(pt, "tablet-puzzle3")
        pt.screenshot(path=str(SHOT_DIR / "tablet-puzzle3.png"), full_page=True)

        # Keyboard test: Reset, select A via Space/Enter, navigate with Arrow keys, place on B2
        pt.locator("#btn-reset").click()
        pt.locator('.tray-slot-btn[data-tray-piece="A"]').focus()
        pt.keyboard.press("Enter")
        pt.locator('.cell[data-cell="0"]').focus()
        pt.keyboard.press("ArrowRight")
        pt.keyboard.press("ArrowDown")
        pt.keyboard.press("Enter")
        assert pt.evaluate("() => window.__P0_DEBUG__.getBoard().A") == cell_index("B2"), "Keyboard navigation placement failed"
        ctx_tab.close()

        browser.close()

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    assert not external_requests, f"External network requests detected (violates offline-ready): {external_requests}"
    print("ALL PLAYWRIGHT E2E CHECKS PASSED (0 console errors, 0 page errors, 0 external requests).")
    print(f"Screenshots saved to {SHOT_DIR}")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(f"E2E FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
