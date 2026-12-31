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
            self.assertIn("Stay Till Sunrise", reels_txt)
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


if __name__ == "__main__":
    unittest.main()
