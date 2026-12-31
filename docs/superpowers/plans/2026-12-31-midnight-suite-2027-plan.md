# The Midnight Suite — Room 2027 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy a bespoke, phone-first New Year 2027 interactive static web experience (*Hôtel Minuit — Suite 2027*) for Layan (`ليان` / `Lily`) in a new private GitHub repository (`tarekokashha/layan-2027`), deployed live to Vercel.

**Architecture:** Single self-contained `index.html` (HTML5 + Vanilla CSS + Vanilla JS + inline SVGs + HTML5 Canvas toys + zero-asset Web Audio API synth) organized into cleanly separated IIFE modules (`CONFIG`, `SFX`, `Store`, `Router`, `Lobby`, `Vault`, `Contract`, `Jackpot`, `Countdown`, `Suite`, `FX`). Verified end-to-end with Python Playwright (`pytest` / `playwright`) against a local HTTP server across mobile (`390×844`) and desktop (`1280×900`) viewports, visually checked in a real browser, pushed to GitHub, and published to Vercel via `api.vercel.com/v13/deployments`.

**Tech Stack:** Static HTML5, Vanilla CSS, Vanilla ES6+ JS, Google Fonts (`Fraunces`, `Plus Jakarta Sans`, `JetBrains Mono`, `Aref Ruqaa`, `IBM Plex Sans Arabic`), Python 3.12 + Playwright Chromium (local automated tests), GitHub (`gh` / `create_github_repository`), Vercel REST API.

**Spec:** `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/9924dc80-270b-4ae7-a462-f1d089bc4b65/2026-12-31-midnight-suite-2027-design.md`

---

## Global Constraints

- **Leave existing repo untouched:** Never modify `/home/antigravity/tarekokashha/hadeel-reward`.
- **Private repo & noindex:** Create `tarekokashha/layan-2027` with `private: true`; include `<meta name="robots" content="noindex">` in `index.html`.
- **Zero runtime dependencies:** Single static `index.html` at repo root; only external network requests are Google Fonts. No backend, no tracking, no framework build step.
- **Visual craft:** Warm champagne linen (`#f5eee2`) micro-weave backdrop, cotton ivory cards (`#fffdf8`), espresso ink (`#1b1215`), antique gold foil (`#c8963e`), velvet crimson (`#a81d34`), VIP emerald (`#157a5a`), velvet obsidian (`#130e12`) for midnight climax. Zero purple-on-dark gradients, zero glowing neon borders, zero dot-grid copy of Hadeel's page.
- **Bilingual typography:** Wrap `ليان` and `رفاعي` in `<bdi lang="ar" dir="rtl">` using `Aref Ruqaa`; include `IBM Plex Sans Arabic` fallback for any multi-line Arabic prose.
- **Editable config block:** Top of `<script>` exposes `CONFIG = { NAME_AR, NAME_EN, NICKNAME, FROM, YEAR, LETTER_PARAGRAPHS }`.
- **Copywriting rule for `رفاعي`:** Strictly deadpan luxury-hotel personification and `[CLASSIFIED]` redaction humor — witty, bold, never crude.
- **Accessibility & motion:** Every hold/drag/scratch interaction has a working tap/keyboard fallback; `prefers-reduced-motion: reduce` disables heavy animations and unlocks immediate clean flows; touch targets `>= 48px`; zero horizontal overflow at `390px` viewport width.

---

## Review Focus

1. **Corrupted or outdated `localStorage` JSON (`layan-suite-2027-v1`)** — If `localStorage` holds malformed JSON, wrong types, or an unknown `step` name, the app must recover cleanly to `fresh()` defaults on load with zero uncaught errors (pinned in Task 1).
2. **Mobile touch-scroll vs. interactive surfaces (`390×844`)** — `touch-action: none` must be scoped *only* to the thumbprint medallion, scratch canvases, signature canvas, and champagne cork handle so scrolling never locks on phones, and every gesture must also offer a working tap/keyboard path (pinned in Tasks 1, 2, 3, 4).
3. **Zero-size canvas initialization inside `[hidden]` sections & high-DPI scaling** — Canvases (scratch foil, ECG, signature pad, mountain sky) must size themselves *after* their section becomes visible using `devicePixelRatio` (capped at 2) and handle window resize without clearing revealed state (pinned in Tasks 2, 3, 5).
4. **Rapid multi-click / double-trigger races** — Rapidly tapping Spin mid-animation, double-popping the champagne cork, or clicking a 4th voucher must be strictly guarded so timers never stack, state stays consistent, and vouchers stay capped at 3 (pinned in Tasks 4, 5).
5. **Clipboard API unavailable or rejected (iOS WebView / non-secure contexts)** — When `navigator.clipboard.writeText` throws or rejects, both the 2027 Pass receipt copy button and the Midnight Deck copy button must reveal a pre-selected readonly fallback textarea with a clear message instead of failing silently (pinned in Task 5).

---

## File Structure

- `/home/antigravity/tarekokashha/layan-2027/index.html` — complete static application (all 6 rooms, CSS design system, SVG art, canvas toys, Web Audio synth, editable `CONFIG`).
- `/home/antigravity/tarekokashha/layan-2027/README.md` — concise guide to editing `CONFIG` and Vercel deployment.
- `/home/antigravity/tarekokashha/layan-2027/docs/superpowers/specs/2026-12-31-midnight-suite-2027-design.md` — committed copy of approved design spec.
- `/home/antigravity/tarekokashha/layan-2027/docs/superpowers/plans/2026-12-31-midnight-suite-2027-plan.md` — committed copy of this plan.
- `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py` — automated Playwright end-to-end test suite (local verification only; not uploaded to Vercel).
- `/home/antigravity/tarekokashha/layan-2027/.vercelignore` — excludes `tests/` and `docs/` if imported via Vercel Git integration.

---

### Task 1: Private Repo Setup, Design System, Core State/Audio Engine & Room 0 (Lobby Check-In)

**Files:**
- Create: `/home/antigravity/tarekokashha/layan-2027/index.html`
- Create: `/home/antigravity/tarekokashha/layan-2027/.vercelignore`
- Create: `/home/antigravity/tarekokashha/layan-2027/docs/superpowers/specs/2026-12-31-midnight-suite-2027-design.md`
- Create: `/home/antigravity/tarekokashha/layan-2027/docs/superpowers/plans/2026-12-31-midnight-suite-2027-plan.md`
- Test: `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py`

**Interfaces:**
- Consumes: Approved spec tokens, copy rules, and `CONFIG` schema.
- Produces:
  - `window.__SUITE__` (non-invasive debug/state handle exposing `{ CONFIG, state, save, go, reset }` for clean verification)
  - `Store` (`KEY = "layan-suite-2027-v1"`, `fresh()`, `load()`, `save()`, `reset()`)
  - `SFX.play(kind)` (`"click" | "tick" | "alarm" | "reel" | "pop" | "chime" | "wax"`) with mute toggle button `#soundToggle` persisted in `localStorage` (`layan-suite-sound`)
  - `Router.go(step)` supporting `STEPS = ["lobby", "vault", "contract", "jackpot", "countdown", "suite"]`, progress rail `#steps` (clickable for visited steps), and section lifecycle hook `onEnter[step]()`
  - Room 0 DOM (`#s-lobby`): `#suiteBadge` (5-tap Easter Egg #1 → `#lobbySecret`), `#scanBtn` (press-and-hold SVG brass thumbprint ring ~2.2s with `touch-action: none`), `#scanFallbackBtn` (appears after 2 pull-aways or immediately on `prefers-reduced-motion`), `#scanLines` (7 stamped rows including crimson `رفاعي (UNSUPERVISED)`), `#scanStatus`, `#lobbyStamp` (`VERIFIED`), and `#enterVaultBtn` CTA.

- [ ] **Step 1: Create private GitHub repo `tarekokashha/layan-2027` and initialize local workspace**
  - Call `create_github_repository` with `name: "layan-2027"`, `private: true`, `description: "Hôtel Minuit — Suite 2027"`.
  - Clone or init git remote at `/home/antigravity/tarekokashha/layan-2027`, copy spec & plan into `docs/superpowers/`, and add `.vercelignore` ignoring `tests/` and `docs/`.

- [ ] **Step 2: Write failing test `test_lobby_and_state_resilience` in `tests/test_midnight_suite.py`**
  - Starts a background Python `http.server` fixture serving `/home/antigravity/tarekokashha/layan-2027`.
  - Asserts:
    1. Injecting corrupt JSON (`"{broken"`) and invalid step (`{"step":"ghost"}`) into `localStorage["layan-suite-2027-v1"]` still loads cleanly on `#s-lobby` with zero `pageerror` / `console.error`.
    2. At mobile `390×844`: `document.documentElement.scrollWidth <= 390` (zero horizontal overflow).
    3. Releasing `#scanBtn` after 250ms twice increments `S.pullAways === 2`, updates `#scanStatus` with teasing text, and reveals `#scanFallbackBtn`.
    4. Tapping `#suiteBadge` 5 times reveals `#lobbySecret` and adds `"lobby"` to `S.secretsFound`.
    5. Holding `#scanBtn` for 2.4s (or clicking `#scanFallbackBtn`) stamps all 7 rows in `#scanLines` (containing `ليان` and `رفاعي`), reveals `#lobbyStamp` and `#enterVaultBtn`, and clicking `#enterVaultBtn` transitions to `#s-vault`.

- [ ] **Step 3: Run test to verify it fails**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_lobby_and_state_resilience -v`
  - Expected: FAIL (`index.html` missing / elements not found).

- [ ] **Step 4: Implement foundation (`CONFIG`, CSS design system, `SFX`, `Store`, `Router`, empty section shells `#s-vault`..`#s-suite`) and Room 0 (`#s-lobby`) in `index.html`**
  - Exact palette tokens, warm diagonal linen-weave background, Google Fonts (`Fraunces`, `Plus Jakarta Sans`, `JetBrains Mono`, `Aref Ruqaa`, `IBM Plex Sans Arabic`), safe-area insets, sound mute toggle, safe JSON state loader with schema validation, Web Audio oscillator synth, and full Lobby press-and-hold fingerprint SVG ring with 7 sequential dossier rows and pull-away roasts.

- [ ] **Step 5: Run test to verify it passes**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_lobby_and_state_resilience -v`
  - Expected: PASS.

- [ ] **Step 6: Commit**
  - `git add . && git commit -m "feat: scaffold Hotel Minuit Suite 2027 design system and lobby check-in"`

---

### Task 2: Room 1 — The 2026 Vault (Gold-Foil Scratch Cards & `رفاعي` Security Trap)

**Files:**
- Modify: `/home/antigravity/tarekokashha/layan-2027/index.html`
- Test: `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py`

**Interfaces:**
- Consumes: `Store` (`S.scratched`, `S.refaieClicked`, `S.refaieTimeSec`, `S.refaieExcuseTried`), `Router.go()`, `onEnter.vault`, `SFX.play()`.
- Produces:
  - Room 1 DOM (`#s-vault`): 3 scratch ticket containers `[data-scratch-id="day"|"night"|"special"]` each containing an ivory reveal card, `<canvas class="foil">` (`touch-action: none`), and accessible `.peel-btn` fallback.
  - Restricted trap button `#refaieBtn` (`CLASSIFIED: رفاعي — DO NOT OPEN`) and modal `#securityModal` (`role="dialog"`, `aria-modal="true"`) with `#secTime` (elapsed seconds since entering vault), `#secGuiltyBtn`, `#secExcuseBtn`, and `#secNote`.
  - `#toContractBtn` (disabled until `S.scratched.length === 3`).

- [ ] **Step 1: Write failing test `test_vault_scratch_and_refaie_trap` in `tests/test_midnight_suite.py`**
  - Navigates into `#s-vault` at `390×844` and asserts:
    1. Each `.foil` canvas has `width > 0` and `height > 0` after `#s-vault` becomes visible (pins Review Focus #3).
    2. `#toContractBtn` starts disabled (`0 of 3 revealed`).
    3. Pointer-dragging strokes across ticket 1's `<canvas class="foil">` clears `>= 45%` and marks `"day"` in `S.scratched`; clicking `.peel-btn` on tickets 2 & 3 reveals `"night"` and `"special"`, enabling `#toContractBtn`.
    4. Clicking `#refaieBtn` opens `#securityModal` showing `CAUGHT` and a positive numeric elapsed time in `#secTime`; clicking `#secExcuseBtn` logs `S.refaieExcuseTried = true`, updates `#secNote`, and hides `#secExcuseBtn`; clicking `#secGuiltyBtn` closes the modal.
    5. Clicking `#toContractBtn` transitions to `#s-contract`.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_vault_scratch_and_refaie_trap -v`
  - Expected: FAIL.

- [ ] **Step 3: Implement Room 1 (`#s-vault`) and `#securityModal` in `index.html`**
  - Brushed metallic champagne-gold foil renderer with subtle diagonal highlights and `"SCRATCH HERE"` stamp; pointer-drag erasing with `destination-out` + gold sparkle canvas overlay; alpha sampling on stroke end with `>= 45%` auto-fade reveal; resize handler preserving already-scratched cards; camera-flash CSS burst + alarm SFX on `#refaieBtn`.

- [ ] **Step 4: Run test to verify it passes**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_vault_scratch_and_refaie_trap -v`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  - `git add index.html tests/test_midnight_suite.py && git commit -m "feat: add 2026 Vault foil scratch cards and Refaie security trap"`

---

### Task 3: Room 2 — The 2027 Renewal Contract (Spring Slider, Chemistry ECG, Signature Pad & Dodging Cancel)

**Files:**
- Modify: `/home/antigravity/tarekokashha/layan-2027/index.html`
- Test: `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py`

**Interfaces:**
- Consumes: `Store` (`S.innocenceAttempts`, `S.finalInnocence`, `S.quizAnswers`, `S.cancelDodges`, `S.signed`), `Router.go()`, `onEnter.contract`, `SFX.play()`.
- Produces:
  - Part A (`#innocenceBox`): `#innocenceRange` (`0..100`, default `50`), `#innocenceReadout`, `#innocenceMsg`, `#lockInnocenceBtn`. Locking `< 70` increments `S.innocenceAttempts`, animates spring-back to `96`, and locks `S.finalInnocence = 96`; locking `>= 70` accepts value directly.
  - Part B (`#ecgBox`): `<canvas id="ecgCanvas">` live chemistry heartbeat monitor + 3 sequential questions (`#contractQ`, `#contractOpts`, `#contractHostNote`, `#contractNextQBtn`) storing answers in `S.quizAnswers`.
  - Part C (`#signBox`): `<canvas id="sigCanvas">` (`touch-action: none`) finger/mouse signature pad, `#clearSigBtn`, `#stampSigBtn` (1-tap `"Stamp Lily's Seal"`), bounded `.dodge-zone` holding `#renewBtn` (enabled once `S.signed === true`) and `#cancelContractBtn` (dodges 3 times, updates `#cancelMsg`, then hides).

- [ ] **Step 1: Write failing test `test_contract_slider_ecg_signature_and_dodge` in `tests/test_midnight_suite.py`**
  - Navigates into `#s-contract` at `390×844` and asserts:
    1. Setting `#innocenceRange` to `20` and clicking `#lockInnocenceBtn` increments `S.innocenceAttempts === 1`, springs slider value to `96`, sets `S.finalInnocence === 96`, and reveals `#ecgBox`.
    2. `#ecgCanvas` initializes with `width > 0 && height > 0`; answering all 3 questions populates `Object.keys(S.quizAnswers).length === 3` and reveals `#signBox`.
    3. `#renewBtn` is initially disabled; triggering `#cancelContractBtn` 3 times increments `S.cancelDodges === 3` and hides `#cancelContractBtn`.
    4. Drawing a stroke on `#sigCanvas` (and testing `#clearSigBtn` + `#stampSigBtn` fallback) sets `S.signed === true` and enables `#renewBtn`.
    5. Resizing viewport does not throw or break `#sigCanvas`; clicking `#renewBtn` transitions to `#s-jackpot`.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_contract_slider_ecg_signature_and_dodge -v`
  - Expected: FAIL.

- [ ] **Step 3: Implement Room 2 (`#s-contract`) in `index.html`**
  - Spring-physics slider with live wobble below `65%` and smooth `requestAnimationFrame` bounce-back to `96%`; canvas ECG engine (`ecgStart`/`ecgStop` tied to active room, double-beat crimson spikes on bold picks); 3 tailored questions; DPR-scaled signature canvas with smooth quadratic curve ink + brass stamp shortcut; bounded dodging cancel button.

- [ ] **Step 4: Run test to verify it passes**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_contract_slider_ecg_signature_and_dodge -v`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  - `git add index.html tests/test_midnight_suite.py && git commit -m "feat: add 2027 Renewal Contract with spring slider, ECG, and signature pad"`

---

### Task 4: Room 3 (3-Reel Midnight Jackpot) & Room 4 (23:59 Champagne Cork Pop & 2027 Fireworks)

**Files:**
- Modify: `/home/antigravity/tarekokashha/layan-2027/index.html`
- Test: `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py`

**Interfaces:**
- Consumes: `Store` (`S.spins`, `S.jackpotHit`, `S.corkPopped`), `Router.go()`, `onEnter.jackpot`, `onEnter.countdown`, `SFX.play()`.
- Produces:
  - Shared `FX` module (`#fxCanvas` full-screen celebration canvas, `FX.confetti(count)`, `FX.fireworks(durationMs)`).
  - Room 3 DOM (`#s-jackpot`): 3 reel strips (`#reel0`, `#reel1`, `#reel2`), `#spinBtn` (guarded while `spinning === true`), `#spinReview`, `#spinCount`, and `#toMidnightBtn` (unlocked once `S.jackpotHit === true` on Spin 3).
  - Room 4 DOM (`#s-countdown`): `#clockReadout` (`23:59:59`), SVG champagne bottle with `#corkHandle` (`touch-action: none`, supports upward drag, hold, or 3 taps), `#corkFallbackBtn` (`Pop for 2027`), `#pressureBar`, `#yearBurst` (`2027` full-screen celebration overlay), transitioning cleanly to `#s-suite` (guarded by `popping` flag against double-triggers).

- [ ] **Step 1: Write failing test `test_jackpot_and_champagne_pop` in `tests/test_midnight_suite.py`**
  - Navigates into `#s-jackpot` at `390×844` and asserts:
    1. Clicking `#spinBtn` rapidly 3 times in 100ms only registers 1 spin (pins Review Focus #4).
    2. Completing 3 sequential spins triggers `S.jackpotHit === true`, displays `Special Night` / `Season 2` / `Stay Till Sunrise`, and reveals `#toMidnightBtn`.
    3. Clicking `#toMidnightBtn` enters `#s-countdown` showing `23:59:59`.
    4. Triggering cork pop (via upward drag or 3 taps on `#corkHandle` / `#corkFallbackBtn`) sets `S.corkPopped === true`, ignores duplicate triggers during animation, shows `#yearBurst`, and lands in `#s-suite`.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_jackpot_and_champagne_pop -v`
  - Expected: FAIL.

- [ ] **Step 3: Implement `FX` canvas celebration engine, Room 3 (`#s-jackpot`), and Room 4 (`#s-countdown`) in `index.html`**
  - Smooth staggered 3-reel deceleration with curated non-duplicate combinations on spins 1–2 and guaranteed Triple Gold Jackpot on spin 3; tactile SVG champagne bottle with pressure bar, rising bubble particles, tremor keyframes, cork pop audio, and 2027 velvet obsidian + champagne-gold fireworks burst (instant clean transition when `prefers-reduced-motion: reduce`).

- [ ] **Step 4: Run test to verify it passes**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_jackpot_and_champagne_pop -v`
  - Expected: PASS.

- [ ] **Step 5: Commit**
  - `git add index.html tests/test_midnight_suite.py && git commit -m "feat: add 3-reel Midnight Jackpot and 2027 champagne pop celebration"`

---

### Task 5: Room 5 — Suite 2027 Unlocked (Mountain Sky, Wax Letter, Dossier, Vouchers, Rigged Rating, Receipt & 36-Card Midnight Deck)

**Files:**
- Modify: `/home/antigravity/tarekokashha/layan-2027/index.html`
- Test: `/home/antigravity/tarekokashha/layan-2027/tests/test_midnight_suite.py`

**Interfaces:**
- Consumes: `CONFIG`, `Store` (all telemetry fields + `S.sparksLaunched`, `S.letterOpened`, `S.secretsFound`, `S.vouchers`, `S.customVoucherText`, `S.rating`, `S.ratingAttempts`, `S.deckCategory`, `S.deckSeen`), `SFX.play()`, `FX`.
- Produces:
  - Room 5 DOM (`#s-suite`):
    - VIP Header (`#suiteSeal` 5-tap Easter Egg #2 → `#suiteSecret`).
    - Interactive Mountain Sky (`#skyBox`, `<canvas id="skyCanvas">`, `#skyWish`, `#skyCounter`).
    - Wax-sealed letter (`#waxEnvelope` → `#letterCard` rendering `CONFIG.LETTER_PARAGRAPHS`).
    - Guest Dossier (`#dossierList`, `#dossierVerdict`).
    - Room Service Vouchers (`#voucherGrid` with 8 buttons `[data-voucher-id]`, max 3 active, `#voucherCount`, `#customVoucherBox` + `#customVoucherInput` when `"custom"` selected).
    - Rigged 5-star host rating (`#starGroup` buttons 1..5, `#starMsg`) unlocking `#passBox`, `#copyPassBtn`, `#copyPassStatus`, `#passFallback` textarea.
    - Replayable **Midnight Deck** (`#deckTabs` switching `"smile" | "flirty" | "deep"`, 12 unique cards each = 36 total, `#deckCard` 3D flip toggle, `#nextCardBtn`, `#copyCardBtn`, `#cardCopyFallback`).
    - `#replayBtn` resetting state cleanly back to `#s-lobby`.

- [ ] **Step 1: Write failing test `test_suite_full_journey_vouchers_deck_and_clipboard_fallback` in `tests/test_midnight_suite.py`**
  - Runs complete suite checks at `390×844` and `1280×900`, asserting:
    1. Tapping `#suiteSeal` 5 times reveals `#suiteSecret`.
    2. Clicking `#skyBox` 5 times increments `S.sparksLaunched === 5`, displays a floating wish in `#skyWish`, and updates `#skyCounter`.
    3. Clicking `#waxEnvelope` reveals `#letterCard` containing all `CONFIG.LETTER_PARAGRAPHS` and Tarek's signature.
    4. Guest Dossier reflects prior recorded state accurately (including `رفاعي` status and innocence attempts).
    5. Selecting 3 vouchers updates `#voucherCount` to `3 / 3`; clicking a 4th voucher does NOT add a 4th (`S.vouchers.length === 3`, pins Review Focus #4); selecting `"custom"` reveals `#customVoucherInput`.
    6. Clicking stars 1, 2, 3 rejects each with roast text and increments `S.ratingAttempts === 3`; clicking star 4 sets `S.rating === 5` and reveals `#passBox`.
    7. Mocking `navigator.clipboard.writeText` to reject and clicking `#copyPassBtn` reveals `#passFallback` populated with her 3 chosen vouchers and dossier summary (pins Review Focus #5).
    8. Midnight Deck has 3 tabs (`smile`, `flirty`, `deep`), each delivering 12 distinct non-repeating cards before cycling, flips smoothly on tap, and `#copyCardBtn` handles clipboard fallback cleanly.
    9. Reloading the page restores `#s-suite` and all selections from `localStorage`; clicking `#replayBtn` resets cleanly to `#s-lobby`; zero `console.error`, zero `pageerror`, zero horizontal overflow on both viewports.

- [ ] **Step 2: Run test to verify it fails**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -k test_suite_full_journey_vouchers_deck_and_clipboard_fallback -v`
  - Expected: FAIL.

- [ ] **Step 3: Implement Room 5 (`#s-suite`), all 8 vouchers, all 36 hand-written Midnight Deck cards, and clipboard fallback utility in `index.html`**
  - Mountain ridge SVG/canvas silhouette beneath interactive golden firework/lantern bursts; wax seal crack animation; full dynamic Guest Dossier verdict generator; 3D perspective card flip CSS with non-repeating Fisher-Yates deck queues per mood; shared `copyWithFallback(text, statusEl, fallbackEl, successMsg)` helper.

- [ ] **Step 4: Run full test suite to verify every test passes**
  - Run: `python3 -m pytest tests/test_midnight_suite.py -v`
  - Expected: ALL 5 tests PASS (`0 failed`).

- [ ] **Step 5: Commit**
  - `git add index.html tests/test_midnight_suite.py && git commit -m "feat: complete Suite 2027 with mountain sky, letter, vouchers, and 36-card Midnight Deck"`

---

### Task 6: README, Visual Browser QA, GitHub Push & Live Vercel Production Deployment

**Files:**
- Create: `/home/antigravity/tarekokashha/layan-2027/README.md`
- Modify (if visual QA spots any polish tweaks): `/home/antigravity/tarekokashha/layan-2027/index.html`

**Interfaces:**
- Consumes: Passing `index.html` and full Playwright test suite from Tasks 1–5; `VERCEL_TOKEN` (via secure `<credential-card>` if not yet present in environment).
- Produces: Clean pushed private repo `tarekokashha/layan-2027` + live verified public HTTPS URL on Vercel (`https://*.vercel.app`).

- [ ] **Step 1: Write `README.md`**
  - Concise instructions for editing `CONFIG` (`NAME_AR`, `NAME_EN`, `NICKNAME`, `FROM`, `LETTER_PARAGRAPHS`) and redeploying to Vercel. Commit to git.

- [ ] **Step 2: Run full visual & interactive QA via `browser` subagent on a live local server**
  - Serve `/home/antigravity/tarekokashha/layan-2027` locally (`IsDaemon: true`), dispatch the `browser` subagent to walk through every room on mobile (`390×844`) and desktop (`1280×900`), inspect typography, Arabic calligraphy alignment, scratch foil appearance, champagne cork celebration, letter readability, voucher grid, and Midnight Deck flip cards. Fix any visual imperfection and re-run `python3 -m pytest tests/test_midnight_suite.py -v`.

- [ ] **Step 3: Push to private GitHub repo `tarekokashha/layan-2027`**
  - Run `git push -u origin main` and verify `gh repo view tarekokashha/layan-2027 --json isPrivate,url` reports `isPrivate: true`.

- [ ] **Step 4: Deploy to Vercel (`target: "production"`) and verify live URL**
  - Check `[ -n "${VERCEL_TOKEN:-}" ]`; if missing, emit `<credential-card kind="http_secret" label="Vercel API Token" allowed-hosts="api.vercel.com" env-var="VERCEL_TOKEN" reason="Deploy Suite 2027 live to Vercel"></credential-card>` and pause for the user to save it.
  - Deploy `index.html` directly to `POST https://api.vercel.com/v13/deployments` (`name: "layan-2027"`, `projectSettings: { framework: null }`, `target: "production"`), poll until `readyState === "READY"`, and verify the live production URL returns HTTP 200 (publicly reachable without a Vercel login wall) and renders cleanly!
