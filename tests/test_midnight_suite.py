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


if __name__ == "__main__":
    unittest.main()
