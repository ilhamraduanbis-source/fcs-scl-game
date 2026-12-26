# P0 Prototype Report — Construct a Counterexample

- **Branch:** `prototype/p0-counterexample` (base: `main` at `82ecab7`)
- **Specification:** GitHub Issue #1
- **Budget:** **RM0** (zero external runtime, zero paid services, zero accounts, zero billing)
- **Scope guardrails:** Exploratory, ungraded gameplay prototype **only**. No Pekan Nusa / RETAK concepts, no official SCL1 assessment questions, no student details, no grades/SCORM, no merge to `main`, and no public deployment enabled.

## 1. What Was Built

- **[`index.html`](index.html)** — Single standalone, offline-ready HTML file (~79 KB) using 100% local vanilla HTML, CSS, SVG, and JavaScript (**0** external network requests).
  - Minimalist, warm tabletop board-game aesthetic (linen/beechwood daylight palette, subtle beveled 3D tokens).
  - 4×4 coordinate board (`A1`–`D4`) with dynamic visual zones (corners, inner 2×2, outer border, 2×2 quadrants) and orthogonal bond/alignment overlays.
  - Non-color piece identification (shape + letter + color): **A** (Circle), **B** (Square), **C** (Triangle), **D** (Diamond).
  - 1-tap start (`Play`) directly into a **2-step interactive Warm-up** (place `A` on `B2`, then move `A` from `B2` to `C2`) with a `Skip` option.
  - Touch-select + touch-place, pointer **drag-and-drop** (with floating ghost token and window-tracked listeners), return-to-tray, **Undo** (including undo after Reset), **Reset** (no annoying confirmation modal), and **Ctrl/Cmd+Z** / **Arrow keys** / **Enter** / **Escape** keyboard accessibility.
  - Progress tracks **puzzle completion only** (e.g., `2 / 3 solved`), stored in `localStorage` with safe in-memory fallback. Not a score or academic grade.
  - Dynamic live condition statuses (icon + text chip, never color alone) and clear **post-submission explanations** citing exact board coordinates after pressing **Test Board**.
- **[`tests/verify-puzzles.mjs`](tests/verify-puzzles.mjs)** — Exhaustive Node.js solver verifying every puzzle.
- **[`tests/e2e-browser.py`](tests/e2e-browser.py)** — Playwright E2E test suite verifying gameplay, viewports, accessibility, offline behavior, and capturing screenshots.

## 2. Exhaustive Puzzle Validation (`node tests/verify-puzzles.mjs`)

| Puzzle | Concept | Pieces | Total Placements | Premises True | Traps (Claim True) | Valid Counterexamples (Claim False) | Redundancy Check (extra solutions if dropped) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1 — Intersection** | Location | 3 (`A–C`) | 3,360 | 16 | 12 | **4** | `P1:+5, P2:+5, P3:+52` |
| **2 — The Loop** | Adjacency | 4 (`A–D`) | 43,680 | 64 | 48 | **16** | `P1:+8, P2:+32, P3:+48, P4:+56` |
| **3 — Crossing Over** | Groups + Adjacency + Location | 4 (`A–D`) | 43,680 | 24 | 16 | **8** | `P1:+64, P2:+64, P3:+100, P4:+16` |

All 3 puzzles:
- Are solvable with **multiple distinct valid counterexamples** (4, 16, and 8 respectively).
- Contain meaningful **valid-premise traps** (12, 48, and 16 respectively) where every rule holds but the claim stays true.
- Have **zero redundant premises** (dropping any single rule expands the valid counterexample space).

## 3. Automated Browser Verification (`python3 tests/e2e-browser.py`)

Result: **PASS** — `0` console errors, `0` page errors, `0` external network requests.

Verified flows:
- 1-tap start into interactive warm-up; repeated tap select/deselect; warm-up steps 1 and 2 completion.
- Puzzle 1: incomplete submit rejected, invalid-rule submit rejected with explanations, undo, reset + undo-after-reset, trap rejected, two distinct valid counterexamples accepted, completion badge survives reset.
- Puzzle 2: pointer drag-and-drop from tray to board (`A → B2`), trap rejected (`A:B2 B:B1 C:C1 D:D1`), loop counterexample accepted (`A:B2 B:B1 C:A1 D:A2`).
- Puzzle 3: trap rejected, valid counterexample accepted (`A:B2 B:B1 C:C1 D:C2`), `3 / 3 solved` readout, return-to-tray + undo.
- Keyboard navigation: `Tab` / `Enter` select, `ArrowRight` / `ArrowDown` grid navigation, `Enter` placement.
- Responsive layouts with zero horizontal overflow at:
  - **Narrow Android phone:** `360 × 740`
  - **Android phone:** `390 × 844`
  - **Tablet:** `768 × 1024`

### Bugs Caught & Fixed During Testing
1. **Mobile scroll offset after `Next Puzzle →`:** Clicking `Next Puzzle →` from the result banner below the board kept the phone viewport scrolled down. Fixed by scrolling to top in `goToLevel()`.
2. **Drag listener reliability:** Moved active drag `pointermove`/`pointerup`/`pointercancel` listeners to `window` during drag operations to avoid dropped drags across touch browsers/WebViews.
3. **Visual polish from screenshot inspection:**
   - Added responsive short labels (`P1`, `P2`, `P3`) below `440px` so all 4 navigation pills fit on one line without horizontal clipping on `360px`–`390px` phones.
   - Hidden subtle cell coordinate text behind occupied tokens so piece bevels sit cleanly.
   - Prevented panel heading wrap across narrow/tablet cards.

## 4. Verification Screenshots

| Entry (Phone 390×844) | Warm-up (Phone 390×844) | Puzzle 1 Trap (Phone 390×844) |
| :---: | :---: | :---: |
| ![Phone Entry](docs/p0-screenshots/phone-entry.png) | ![Phone Warm-up](docs/p0-screenshots/phone-warmup.png) | ![Phone Puzzle 1 Trap](docs/p0-screenshots/phone-puzzle1-trap.png) |

| Puzzle 2 Solved (Phone 390×844) | Puzzle 3 Solved (Phone 390×844) | Puzzle 3 Solved (Tablet 768×1024) |
| :---: | :---: | :---: |
| ![Phone Puzzle 2 Solved](docs/p0-screenshots/phone-puzzle2-solved.png) | ![Phone Puzzle 3 Solved](docs/p0-screenshots/phone-puzzle3-solved.png) | ![Tablet Puzzle 3](docs/p0-screenshots/tablet-puzzle3.png) |

## 5. How to Play / Preview on Android Phone

1. **Direct interactive preview in this conversation:** Open the attached standalone HTML preview artifact (`p0-counterexample-preview.html`) right in the conversation.
2. **Offline standalone file (no hosting required):** Download `index.html` from this PR branch onto your Android device and open it in Chrome/any browser — works completely offline with zero setup.
3. **No public deployment enabled** (per Issue #1 acceptance check #5, neither GitHub Pages nor any external hosting was activated).

## 6. Known Limitations

- Tested in headless Chromium (`Playwright`) with touch emulation and `360×740`, `390×844`, `768×1024` viewports — **physical Android device playtest** by the Project Owner is still needed to validate finger ergonomics, system gesture edge conflicts, and haptic feedback.
- `localStorage` persistence may be cleared or blocked in strict private-browsing/WebView contexts (gracefully falls back to in-memory tracking).
- Read-only `window.__P0_DEBUG__` helper is included purely for E2E assertions and exposes no mutation/cheating actions.
- Screen-reader announcement behavior was verified via DOM `aria-live` attributes and `aria-label` structure, not yet tested on physical TalkBack.
