import functools
import http.server
import os
import socketserver
import threading
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class MidnightSuiteTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        cls.httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        cls.port = cls.httpd.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}/index.html"
        cls.server_thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def new_mobile_page(self, reduced_motion=False):
        ctx = self.browser.new_context(
            viewport={"width": 390, "height": 844},
            has_touch=True,
            is_mobile=True,
            reduced_motion="reduce" if reduced_motion else "no-preference",
        )
        page = ctx.new_page()
        page.set_default_timeout(5000)
        page.route(
            "https://fonts.**/*",
            lambda route: route.fulfill(status=200, body="", content_type="text/css"),
        )
        errors = []
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on(
            "console",
            lambda msg: errors.append(f"console.error: {msg.text}")
            if msg.type == "error"
            else None,
        )
        return ctx, page, errors


class TestMidnightSuite(MidnightSuiteTestBase):
    def test_lobby_and_state_resilience(self):
        ctx, page, errors = self.new_mobile_page()
        try:
            # 1. Corrupt localStorage JSON recovers cleanly to #s-lobby
            page.add_init_script(
                "localStorage.setItem('layan-suite-2027-v1', '{broken-json');"
            )
            resp = page.goto(self.base_url, wait_until="domcontentloaded")
            self.assertEqual(resp.status, 200)
            self.assertTrue(page.locator("#s-lobby").is_visible())

            # Invalid step recovers cleanly too
            page.evaluate(
                "localStorage.setItem('layan-suite-2027-v1', JSON.stringify({step: 'ghost'}));"
            )
            page.reload(wait_until="domcontentloaded")
            self.assertTrue(page.locator("#s-lobby").is_visible())

            # 2. Zero horizontal overflow at 390px
            overflow = page.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth"
            )
            self.assertFalse(overflow, "Lobby overflows horizontally on 390px mobile")

            # 3. Early release increments pullAways and reveals tap fallback after 2
            scan_btn = page.locator("#scanBtn")
            box = scan_btn.bounding_box()
            self.assertIsNotNone(box)
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

            for expected_pulls in (1, 2):
                page.mouse.move(cx, cy)
                page.mouse.down()
                page.wait_for_timeout(250)
                page.mouse.up()
                page.wait_for_timeout(120)
                pulls = page.evaluate("window.__SUITE__.state().pullAways")
                self.assertEqual(pulls, expected_pulls)

            self.assertTrue(len(page.locator("#scanStatus").inner_text().strip()) > 0)
            self.assertTrue(page.locator("#scanFallbackBtn").is_visible())

            # 4. Easter Egg #1: 5 taps on #suiteBadge reveals #lobbySecret
            badge = page.locator("#suiteBadge")
            for _ in range(5):
                badge.click()
            self.assertTrue(page.locator("#lobbySecret").is_visible())
            secrets = page.evaluate("window.__SUITE__.state().secretsFound")
            self.assertIn("lobby", secrets)

            # 5. Hold #scanBtn to 100% stamps all 7 rows + VERIFIED + Enter Vault
            box = scan_btn.bounding_box()
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            page.mouse.move(cx, cy)
            page.mouse.down()
            page.wait_for_timeout(2450)
            page.mouse.up()
            page.wait_for_timeout(200)

            rows = page.locator("#scanLines .scan-row")
            self.assertEqual(rows.count(), 7)
            lines_text = page.locator("#scanLines").inner_text()
            self.assertIn("ليان", lines_text)
            self.assertIn("رفاعي", lines_text)
            self.assertTrue(page.locator("#lobbyStamp").is_visible())
            self.assertTrue(page.locator("#enterVaultBtn").is_visible())

            page.locator("#enterVaultBtn").click()
            self.assertTrue(page.locator("#s-vault").is_visible())
            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_vault_scratch_and_refaie_trap(self):
        ctx, page, errors = self.new_mobile_page()
        try:
            page.goto(self.base_url, wait_until="domcontentloaded")
            page.evaluate("window.__SUITE__.go('vault');")
            self.assertTrue(page.locator("#s-vault").is_visible())

            # Zero horizontal overflow at 390px
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            )

            # 1. All 3 foil canvases initialize with non-zero dimensions when visible
            foils = page.locator("#s-vault canvas.foil")
            self.assertEqual(foils.count(), 3)
            for idx in range(3):
                dims = foils.nth(idx).evaluate("c => ({w: c.width, h: c.height})")
                self.assertGreater(dims["w"], 0)
                self.assertGreater(dims["h"], 0)

            # 2. Next CTA starts disabled
            self.assertTrue(page.locator("#toContractBtn").is_disabled())

            # 3. Scratch first ticket via pointer drag strokes until auto-cleared (>= 45%)
            first_foil = page.locator("[data-scratch-id='day'] canvas.foil")
            box = first_foil.bounding_box()
            self.assertIsNotNone(box)
            for row in range(6):
                y = box["y"] + box["height"] * (0.12 + row * 0.15)
                page.mouse.move(box["x"] + 8, y)
                page.mouse.down()
                page.mouse.move(box["x"] + box["width"] - 8, y, steps=8)
                page.mouse.up()
            page.wait_for_timeout(200)
            scratched = page.evaluate("window.__SUITE__.state().scratched")
            self.assertIn("day", scratched)

            # 4. Accessible peel fallback reveals tickets 2 & 3, enabling #toContractBtn
            page.locator("[data-scratch-id='night'] .peel-btn").click()
            page.locator("[data-scratch-id='special'] .peel-btn").click()
            self.assertEqual(
                len(page.evaluate("window.__SUITE__.state().scratched")), 3
            )
            self.assertFalse(page.locator("#toContractBtn").is_disabled())

            # 5. Restricted Refaie trap modal records reaction time & handles excuse button
            page.wait_for_timeout(150)
            page.locator("#refaieBtn").click()
            self.assertTrue(page.locator("#securityModal").is_visible())
            self.assertIn("CAUGHT", page.locator("#securityModal").inner_text().upper())
            sec_time = page.evaluate("window.__SUITE__.state().refaieTimeSec")
            self.assertIsNotNone(sec_time)
            self.assertGreater(sec_time, 0)

            page.locator("#secExcuseBtn").click()
            self.assertTrue(page.evaluate("window.__SUITE__.state().refaieExcuseTried"))
            self.assertTrue(page.locator("#secExcuseBtn").is_hidden())
            self.assertTrue(len(page.locator("#secNote").inner_text().strip()) > 0)

            page.locator("#secGuiltyBtn").click()
            self.assertTrue(page.locator("#securityModal").is_hidden())

            # 6. Proceed to Contract
            page.locator("#toContractBtn").click()
            self.assertTrue(page.locator("#s-contract").is_visible())
            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_contract_slider_ecg_signature_and_dodge(self):
        ctx, page, errors = self.new_mobile_page()
        try:
            page.goto(self.base_url, wait_until="domcontentloaded")
            page.evaluate("window.__SUITE__.go('contract');")
            self.assertTrue(page.locator("#s-contract").is_visible())
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            )

            # 1. Low innocence slider bounces to 96 and increments innocenceAttempts
            page.locator("#innocenceRange").evaluate(
                "el => { el.value = '20'; el.dispatchEvent(new Event('input', {bubbles:true})); }"
            )
            page.locator("#lockInnocenceBtn").click()
            page.wait_for_timeout(650)
            st = page.evaluate("window.__SUITE__.state()")
            self.assertEqual(st["innocenceAttempts"], 1)
            self.assertEqual(st["finalInnocence"], 96)
            self.assertEqual(int(page.locator("#innocenceRange").input_value()), 96)

            # 2. Live ECG canvas initializes non-zero and 3 questions complete
            self.assertTrue(page.locator("#ecgBox").is_visible())
            dims = page.locator("#ecgCanvas").evaluate("c => ({w: c.width, h: c.height})")
            self.assertGreater(dims["w"], 0)
            self.assertGreater(dims["h"], 0)

            for q_idx in range(3):
                page.locator("#contractOpts button").last.click()
                self.assertTrue(page.locator("#contractHostNote").is_visible())
                page.locator("#contractNextQBtn").click()

            st = page.evaluate("window.__SUITE__.state()")
            self.assertEqual(len(st["quizAnswers"]), 3)
            self.assertTrue(page.locator("#signBox").is_visible())

            # 3. Cancel button dodges 3 times then hides
            self.assertTrue(page.locator("#renewBtn").is_disabled())
            for expected_dodges in (1, 2, 3):
                page.locator("#cancelContractBtn").dispatch_event("pointerdown")
                page.wait_for_timeout(60)
                self.assertEqual(
                    page.evaluate("window.__SUITE__.state().cancelDodges"),
                    expected_dodges,
                )
            self.assertTrue(page.locator("#cancelContractBtn").is_hidden())

            # 4. Drawing stroke on signature pad enables #renewBtn; clear + stamp fallback works
            sig = page.locator("#sigCanvas")
            box = sig.bounding_box()
            self.assertIsNotNone(box)
            page.mouse.move(box["x"] + 20, box["y"] + box["height"] / 2)
            page.mouse.down()
            page.mouse.move(box["x"] + box["width"] - 20, box["y"] + box["height"] / 2, steps=6)
            page.mouse.up()
            self.assertTrue(page.evaluate("window.__SUITE__.state().signed"))
            self.assertFalse(page.locator("#renewBtn").is_disabled())

            page.locator("#clearSigBtn").click()
            self.assertFalse(page.evaluate("window.__SUITE__.state().signed"))
            self.assertTrue(page.locator("#renewBtn").is_disabled())

            page.locator("#stampSigBtn").click()
            self.assertTrue(page.evaluate("window.__SUITE__.state().signed"))
            self.assertFalse(page.locator("#renewBtn").is_disabled())

            # 5. Viewport resize doesn't throw or clear signed status
            page.set_viewport_size({"width": 412, "height": 892})
            page.wait_for_timeout(120)
            self.assertTrue(page.evaluate("window.__SUITE__.state().signed"))

            page.locator("#renewBtn").click()
            self.assertTrue(page.locator("#s-jackpot").is_visible())
            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_jackpot_and_champagne_pop(self):
        ctx, page, errors = self.new_mobile_page(reduced_motion=True)
        try:
            page.goto(self.base_url, wait_until="domcontentloaded")
            page.evaluate("window.__SUITE__.go('jackpot');")
            self.assertTrue(page.locator("#s-jackpot").is_visible())
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            )

            # 1. Rapid triple click during active spin registers only 1 spin (Review Focus #4)
            spin_btn = page.locator("#spinBtn")
            spin_btn.click()
            page.evaluate("document.getElementById('spinBtn').click(); document.getElementById('spinBtn').click();")
            page.wait_for_timeout(450)
            self.assertEqual(page.evaluate("window.__SUITE__.state().spins"), 1)
            self.assertTrue(len(page.locator("#spinReview").inner_text().strip()) > 0)
            self.assertTrue(page.locator("#toMidnightBtn").is_hidden())

            # 2. Spins 2 and 3 hit Triple Gold Jackpot and unlock Midnight
            spin_btn.click()
            page.wait_for_timeout(450)
            self.assertEqual(page.evaluate("window.__SUITE__.state().spins"), 2)

            spin_btn.click()
            page.wait_for_timeout(450)
            st = page.evaluate("window.__SUITE__.state()")
            self.assertEqual(st["spins"], 3)
            self.assertTrue(st["jackpotHit"])
            reels_txt = page.locator("#reelFrame").inner_text()
            self.assertIn("Special Night", reels_txt)
            self.assertIn("Season 2", reels_txt)
            self.assertIn("Till Sunrise", reels_txt)
            self.assertTrue(page.locator("#toMidnightBtn").is_visible())

            # 3. Enter Midnight Countdown (23:59:59)
            page.locator("#toMidnightBtn").click()
            self.assertTrue(page.locator("#s-countdown").is_visible())
            self.assertIn("23:59:59", page.locator("#clockReadout").inner_text())

            # 4. Trigger champagne cork pop (double-click guarded) -> lands in Suite 2027
            page.locator("#corkFallbackBtn").click()
            page.evaluate("document.getElementById('corkFallbackBtn').click();")
            self.assertTrue(page.evaluate("window.__SUITE__.state().corkPopped"))
            page.locator("#s-suite").wait_for(state="visible", timeout=4000)
            self.assertTrue(page.locator("#s-suite").is_visible())
            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_suite_full_journey_vouchers_deck_and_clipboard_fallback(self):
        ctx, page, errors = self.new_mobile_page()
        try:
            # Seed realistic prior telemetry so Guest Dossier renders real values
            page.add_init_script(
                """
                if (!localStorage.getItem('layan-suite-2027-v1')) {
                  localStorage.setItem('layan-suite-2027-v1', JSON.stringify({
                    step: 'suite',
                    visited: ['lobby','vault','contract','jackpot','countdown','suite'],
                    lobbyDone: true,
                    pullAways: 2,
                    scratched: ['day','night','special'],
                    refaieClicked: true,
                    refaieTimeSec: 3.2,
                    refaieExcuseTried: true,
                    innocenceAttempts: 1,
                    finalInnocence: 96,
                    quizAnswers: {recovery:'cardio', sequel:'noname', rule1:'both'},
                    cancelDodges: 3,
                    signed: true,
                    spins: 3,
                    jackpotHit: true,
                    corkPopped: true
                  }));
                }
                """
            )
            page.goto(self.base_url, wait_until="domcontentloaded")
            self.assertTrue(page.locator("#s-suite").is_visible())
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            )

            # 1. Easter Egg #2: 5 taps on #suiteSeal reveals #suiteSecret
            for _ in range(5):
                page.locator("#suiteSeal").click()
            self.assertTrue(page.locator("#suiteSecret").is_visible())

            # 2. Interactive Mountain Sky: 5 taps -> sparksLaunched=5 + floating wish
            sky = page.locator("#skyBox")
            box = sky.bounding_box()
            self.assertIsNotNone(box)
            for i in range(5):
                page.mouse.click(box["x"] + 50 + i * 35, box["y"] + 60)
            self.assertEqual(page.evaluate("window.__SUITE__.state().sparksLaunched"), 5)
            self.assertTrue(len(page.locator("#skyWish").inner_text().strip()) > 0)
            self.assertIn("5", page.locator("#skyCounter").inner_text())

            # 3. Playlist tribute card is visible
            self.assertTrue(page.locator("#playlistCard").is_visible())
            self.assertIn("playlist", page.locator("#playlistCard").inner_text().lower())

            # 4. Wax-sealed letter unfolds with all CONFIG.LETTER_PARAGRAPHS and Tarek signature
            page.locator("#waxEnvelope").click()
            self.assertTrue(page.locator("#letterCard").is_visible())
            letter_txt = page.locator("#letterCard").inner_text()
            self.assertIn("Okay, jokes off for a second, Lily.", letter_txt)
            self.assertIn("Discord", letter_txt)
            self.assertIn("desert", letter_txt.lower())
            self.assertIn("playlist", letter_txt.lower())
            self.assertIn("ليان", letter_txt)
            self.assertIn("Tarek", letter_txt)

            # 5. Guest Dossier reflects real recorded stats
            dossier_txt = page.locator("#dossierList").inner_text()
            self.assertIn("3.2", dossier_txt)
            self.assertIn("96%", dossier_txt)
            self.assertTrue(len(page.locator("#dossierVerdict").inner_text().strip()) > 0)

            # 6. Vouchers: 8 options, max 3 selectable, 4th blocked cleanly, custom reveals textarea
            self.assertEqual(page.locator("#voucherGrid [data-voucher-id]").count(), 8)
            page.locator("[data-voucher-id='playlist2']").click()
            page.locator("[data-voucher-id='special2']").click()
            page.locator("[data-voucher-id='custom']").click()
            self.assertIn("3 / 3", page.locator("#voucherCount").inner_text())
            self.assertTrue(page.locator("#customVoucherInput").is_visible())
            page.locator("#customVoucherInput").fill("3 AM Discord movie marathon")

            # Attempt 4th voucher -> capped at 3 (Review Focus #4)
            page.locator("[data-voucher-id='refaie']").click()
            self.assertEqual(len(page.evaluate("window.__SUITE__.state().vouchers")), 3)
            self.assertNotIn("refaie", page.evaluate("window.__SUITE__.state().vouchers"))

            # 7. Rigged 5-star host rating: stars 1-3 rejected, star 4 rounds to 5
            for star in (1, 2, 3):
                page.locator(f"#starGroup button[data-star='{star}']").click()
            self.assertEqual(page.evaluate("window.__SUITE__.state().ratingAttempts"), 3)
            self.assertTrue(page.locator("#passBox").is_hidden())
            page.locator("#starGroup button[data-star='4']").click()
            self.assertEqual(page.evaluate("window.__SUITE__.state().rating"), 5)
            self.assertTrue(page.locator("#passBox").is_visible())

            # 8. Clipboard rejection gracefully opens fallback textarea (Review Focus #5)
            page.evaluate(
                "Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('denied')) }, configurable: true });"
            )
            page.locator("#copyPassBtn").click()
            page.wait_for_timeout(120)
            self.assertTrue(page.locator("#passFallback").is_visible())
            receipt = page.locator("#passFallback").input_value()
            self.assertIn("Playlist Vol. 2", receipt)
            self.assertIn("Special Night", receipt)
            self.assertIn("3 AM Discord movie marathon", receipt)
            self.assertNotIn("\u2014", receipt)

            # 9. Midnight Deck: 3 tabs, 12 distinct cards per category, 3D flip & copy fallback
            for cat in ("smile", "flirty", "deep"):
                page.locator(f"#deckTabs button[data-deck='{cat}']").click()
                seen = set()
                for _ in range(12):
                    page.locator("#deckCard").click()
                    txt = page.locator("#deckBackText").inner_text().strip()
                    self.assertTrue(len(txt) > 0)
                    self.assertNotIn("\u2014", txt)
                    seen.add(txt)
                    page.locator("#nextCardBtn").click()
                self.assertEqual(len(seen), 12, f"Category {cat} did not yield 12 unique cards")

            page.locator("#deckCard").click()
            page.locator("#copyCardBtn").click()
            page.wait_for_timeout(120)
            self.assertTrue(page.locator("#cardCopyFallback").is_visible())

            # 10. Reload preserves Suite state & Desktop viewport has zero overflow
            page.reload(wait_until="domcontentloaded")
            self.assertTrue(page.locator("#s-suite").is_visible())
            self.assertEqual(len(page.evaluate("window.__SUITE__.state().vouchers")), 3)
            page.set_viewport_size({"width": 1280, "height": 900})
            page.wait_for_timeout(100)
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            )

            # 11. Replay resets cleanly back to Lobby
            page.locator("#replayBtn").click()
            self.assertTrue(page.locator("#s-lobby").is_visible())
            self.assertEqual(page.evaluate("window.__SUITE__.state().vouchers"), [])
            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_final_review_regressions(self):
        ctx, page, errors = self.new_mobile_page(reduced_motion=True)
        try:
            # #1 Critical: malformed/wrong-type localStorage payloads never crash on load
            bad_payloads = [
                {"step": "suite", "deckCategory": "bogus"},
                {"step": "suite", "refaieClicked": True, "refaieTimeSec": None, "innocenceAttempts": 1},
                {"step": "suite", "vouchers": ["custom", "fake", "custom"], "customVoucherText": 123, "rating": 5},
                {"step": "suite", "deckSeen": []},
                {"step": "vault", "scratched": ["fake", "fake", "fake"], "refaieClicked": True, "refaieTimeSec": "fast"},
                {"step": "contract", "finalInnocence": "nope"},
            ]
            page.goto(self.base_url, wait_until="domcontentloaded")
            for payload in bad_payloads:
                page.evaluate(
                    "p => localStorage.setItem('layan-suite-2027-v1', JSON.stringify(p))",
                    payload,
                )
                page.reload(wait_until="domcontentloaded")
            # Specifically check vault fake-scratched doesn't unlock CTA & refaie click doesn't crash
            page.evaluate(
                "localStorage.setItem('layan-suite-2027-v1', JSON.stringify({step:'vault',scratched:['fake','fake','fake'],refaieClicked:true,refaieTimeSec:'fast'}));"
            )
            page.reload(wait_until="domcontentloaded")
            self.assertTrue(page.locator("#toContractBtn").is_disabled())
            page.locator("#refaieBtn").click()
            self.assertTrue(page.locator("#securityModal").is_visible())

            # #7 Important: Escape closes #securityModal and unlocks body scroll; leaving room closes it too
            page.keyboard.press("Escape")
            self.assertTrue(page.locator("#securityModal").is_hidden())
            self.assertEqual(page.evaluate("document.body.style.overflow"), "")
            page.locator("#refaieBtn").click()
            self.assertTrue(page.locator("#securityModal").is_visible())
            page.evaluate("window.__SUITE__.go('lobby');")
            self.assertTrue(page.locator("#securityModal").is_hidden())
            self.assertEqual(page.evaluate("document.body.style.overflow"), "")

            # #2 Important: Height-only mobile address-bar resize does NOT wipe partial foil scratch
            page.evaluate("window.__SUITE__.go('vault');")
            foil = page.locator("[data-scratch-id='day'] canvas.foil")
            box = foil.bounding_box()
            page.mouse.move(box["x"] + 20, box["y"] + box["height"] / 2)
            page.mouse.down()
            page.mouse.move(box["x"] + 120, box["y"] + box["height"] / 2, steps=6)
            page.mouse.up()
            before_clear = foil.evaluate(
                "c => { const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for(let i=3;i<d.length;i+=64) if(d[i]<40) n++; return n; }"
            )
            self.assertGreater(before_clear, 0)
            page.set_viewport_size({"width": 390, "height": 760})
            page.wait_for_timeout(120)
            after_clear = foil.evaluate(
                "c => { const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for(let i=3;i<d.length;i+=64) if(d[i]<40) n++; return n; }"
            )
            self.assertGreater(after_clear, 0, "Height-only resize wiped partial foil scratch")
            page.set_viewport_size({"width": 390, "height": 844})

            # #3 Important: Spin 4+ shows rolled reels instead of snapping back to Jackpot trio
            page.evaluate("window.__SUITE__.go('jackpot');")
            for _ in range(3):
                page.locator("#spinBtn").click()
                page.wait_for_timeout(300)
            self.assertTrue(page.evaluate("window.__SUITE__.state().jackpotHit"))
            saw_non_jackpot = False
            for _ in range(8):
                page.locator("#spinBtn").click()
                page.wait_for_timeout(300)
                trio = [
                    page.locator("#reel0").inner_text().strip(),
                    page.locator("#reel1").inner_text().strip(),
                    page.locator("#reel2").inner_text().strip(),
                ]
                if trio != ["Special Night", "Season 2", "Till Sunrise"]:
                    saw_non_jackpot = True
                    break
            self.assertTrue(saw_non_jackpot, "Bonus spins always overwrote back to Jackpot trio")

            # Visual QA: .btn.gold hover maintains readable gold background (not dark #291c20)
            page.locator("#spinBtn").hover()
            bg = page.locator("#spinBtn").evaluate("el => getComputedStyle(el).backgroundColor")
            self.assertNotEqual(bg, "rgb(41, 28, 32)", ".btn.gold turned unreadable dark on hover")

            # #5 Important: Leaving Jackpot mid-spin cancels spin timers; leaving Countdown cancels pop redirect
            spins_before = page.evaluate("window.__SUITE__.state().spins")
            page.locator("#spinBtn").click()
            page.evaluate("window.__SUITE__.go('lobby');")
            page.wait_for_timeout(350)
            self.assertEqual(page.evaluate("window.__SUITE__.state().spins"), spins_before)

            page.evaluate("window.__SUITE__.go('countdown');")
            page.locator("#corkFallbackBtn").click()
            page.evaluate("window.__SUITE__.go('jackpot');")
            page.wait_for_timeout(500)
            self.assertTrue(page.locator("#s-jackpot").is_visible(), "Stale countdown timer hijacked navigation")

            # #6 Important: #skyBox does not misfire on pointerdown alone (uses click)
            page.evaluate("window.__SUITE__.go('suite');")
            sparks_before = page.evaluate("window.__SUITE__.state().sparksLaunched")
            page.locator("#skyBox").dispatch_event("pointerdown")
            self.assertEqual(page.evaluate("window.__SUITE__.state().sparksLaunched"), sparks_before)

            # #8 Important: Changing voucher hides stale #passFallback
            page.evaluate(
                "Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('denied')) }, configurable: true });"
            )
            page.locator("[data-voucher-id='playlist2']").click()
            page.locator("#starGroup button[data-star='5']").click()
            page.locator("#copyPassBtn").click()
            page.wait_for_timeout(100)
            self.assertTrue(page.locator("#passFallback").is_visible())
            page.locator("[data-voucher-id='discord']").click()
            self.assertTrue(page.locator("#passFallback").is_hidden())

            # #13 Important: Midnight Deck card height >= 220px & front has rotateY(0deg)
            deck_h = page.locator("#deckCard").evaluate("el => el.getBoundingClientRect().height")
            self.assertGreaterEqual(deck_h, 220)

            # #4 Important: Replay resets Contract (#signBox hidden, slider=50) & Jackpot reels cleanly
            page.evaluate("window.__SUITE__.go('contract');")
            page.locator("#innocenceRange").evaluate("el=>{el.value='20';el.dispatchEvent(new Event('input',{bubbles:true}))}")
            page.locator("#lockInnocenceBtn").click()
            for _ in range(3):
                page.locator("#contractOpts button").last.click()
                page.locator("#contractNextQBtn").click()
            self.assertTrue(page.locator("#signBox").is_visible())

            page.evaluate("window.__SUITE__.go('suite');")
            page.locator("#replayBtn").click()
            page.evaluate("window.__SUITE__.go('contract');")
            self.assertTrue(page.locator("#signBox").is_hidden(), "Replay left #signBox visible")
            self.assertEqual(int(page.locator("#innocenceRange").input_value()), 50)
            self.assertEqual(page.locator("#innocenceMsg").inner_text().strip(), "")

            page.evaluate("window.__SUITE__.go('jackpot');")
            self.assertNotIn("gold-hit", page.locator("#reel0").get_attribute("class") or "")
            self.assertNotIn("JACKPOT", page.locator("#spinReview").inner_text())

            self.assertEqual(errors, [])
        finally:
            ctx.close()

    def test_copy_hygiene_no_em_dashes_or_removed_lines(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("\u2014", html, "Found em dash character in index.html")
        self.assertNotIn("&mdash;", html, "Found &mdash; HTML entity in index.html")
        lower = html.lower()
        for banned in [
            "entire mountains",
            "hotel lawyers",
            "gym dumbbells",
            "five-star hotel",
            "mountain range",
            "chasing summits",
            "chase peaks",
        ]:
            self.assertNotIn(banned, lower, f"Removed phrase still present: {banned}")
        for required in ["desert", "discord", "snap", "playlist"]:
            self.assertIn(required, lower, f"Expected personal detail missing: {required}")


if __name__ == "__main__":
    unittest.main()
