import json
import os
import time
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

from .ultis import extract_universal_data


class Browser:
    """Playwright-based browser controller with TikTok API response interception."""

    def __init__(
        self,
        url="https://www.tiktok.com/explore?lang=en",
        show_br=False,
        proxy=None,
        cookies=None,
        user_data_dir=None,
        locale="en-US",
        channel="chrome",
    ):
        self.url = url
        self.show_br = show_br
        self.proxy = proxy
        self.cookies = cookies
        self.user_data_dir = user_data_dir
        self.locale = locale
        self.channel = channel

        self._pw = None
        self._browser = None
        self._context = None
        self.page = None
        self._captured = []
        self._capture_patterns = []

    def launch_browser(self, navigate=True):
        """Launch Chromium/Chrome via Playwright and attach response listener."""
        if self.page is not None:
            if navigate and self.url:
                self.goto(self.url)
            return

        self._pw = sync_playwright().start()
        launch_args = [
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-blink-features=AutomationControlled",
            "--disable-notifications",
        ]
        launch_kwargs = {
            "headless": not self.show_br,
            "args": launch_args,
        }
        if self.proxy:
            if isinstance(self.proxy, str):
                launch_kwargs["proxy"] = {"server": self.proxy}
            else:
                launch_kwargs["proxy"] = self.proxy

        context_kwargs = {
            "viewport": {"width": 1440, "height": 900},
            "locale": self.locale,
        }

        if self.user_data_dir:
            persistent_kwargs = {**launch_kwargs, **context_kwargs}
            self._context = self._launch_persistent_with_fallback(
                self.user_data_dir, persistent_kwargs
            )
            self.page = (
                self._context.pages[0]
                if self._context.pages
                else self._context.new_page()
            )
        else:
            self._browser = self._launch_with_fallback(launch_kwargs)
            self._context = self._browser.new_context(**context_kwargs)
            self.page = self._context.new_page()

        if self.cookies:
            self.set_cookies(self.cookies)

        self.page.on("response", self._on_response)

        if navigate and self.url:
            self.goto(self.url)

    # Backward-compatible typo alias from the original codebase
    launch_borwser = launch_browser

    def _launch_with_fallback(self, launch_kwargs):
        if self.channel:
            try:
                return self._pw.chromium.launch(channel=self.channel, **launch_kwargs)
            except Exception:
                pass
        return self._pw.chromium.launch(**launch_kwargs)

    def _launch_persistent_with_fallback(self, user_data_dir, kwargs):
        if self.channel:
            try:
                return self._pw.chromium.launch_persistent_context(
                    user_data_dir, channel=self.channel, **kwargs
                )
            except Exception:
                pass
        return self._pw.chromium.launch_persistent_context(user_data_dir, **kwargs)

    def set_cookies(self, cookies):
        """Load cookies from a list of dicts, a cookie header string, or a JSON file path."""
        if isinstance(cookies, str):
            if os.path.isfile(cookies):
                with open(cookies, "r", encoding="utf-8") as f:
                    cookies = json.load(f)
            else:
                parsed = []
                for part in cookies.split(";"):
                    if "=" in part:
                        name, value = part.strip().split("=", 1)
                        parsed.append(
                            {
                                "name": name.strip(),
                                "value": value.strip(),
                                "domain": ".tiktok.com",
                                "path": "/",
                            }
                        )
                cookies = parsed

        if isinstance(cookies, dict):
            cookies = [
                {
                    "name": k,
                    "value": str(v),
                    "domain": ".tiktok.com",
                    "path": "/",
                }
                for k, v in cookies.items()
            ]

        if isinstance(cookies, list) and cookies:
            normalized = []
            for c in cookies:
                if not isinstance(c, dict) or "name" not in c or "value" not in c:
                    continue
                item = {
                    "name": str(c["name"]),
                    "value": str(c["value"]),
                    "domain": c.get("domain", ".tiktok.com"),
                    "path": c.get("path", "/"),
                }
                if "expires" in c and isinstance(c["expires"], (int, float)):
                    item["expires"] = c["expires"]
                if "httpOnly" in c:
                    item["httpOnly"] = bool(c["httpOnly"])
                if "secure" in c:
                    item["secure"] = bool(c["secure"])
                if c.get("sameSite") in ("Strict", "Lax", "None"):
                    item["sameSite"] = c["sameSite"]
                normalized.append(item)
            if normalized:
                self._context.add_cookies(normalized)

    def _on_response(self, response):
        url = response.url
        if not self._capture_patterns:
            return
        if not any(pat in url for pat in self._capture_patterns):
            return

        status = response.status
        body_text = ""
        data = None
        try:
            body_text = response.text()
            if body_text:
                data = json.loads(body_text)
        except Exception:
            data = None

        query = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        self._captured.append(
            {
                "url": url,
                "status": status,
                "query": query,
                "data": data,
                "raw_length": len(body_text),
            }
        )

    def start_capture(self, patterns):
        """Begin capturing JSON responses whose URLs contain any string in `patterns`."""
        self._capture_patterns = list(patterns)
        self._captured.clear()

    def clear_captured(self):
        self._captured.clear()

    def drain_captured(self):
        items = list(self._captured)
        self._captured.clear()
        return items

    def goto(self, url, wait_ms=3000):
        self.url = url
        self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
        if wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def dismiss_modals(self):
        try:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(200)
        except Exception:
            pass

    def scroll_down(self, distance=2200, wait_ms=2000):
        try:
            self.page.mouse.wheel(0, distance)
        except Exception:
            self.page.evaluate(f"window.scrollBy(0, {int(distance)})")
        if wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)

    def click_refresh_if_present(self, wait_ms=3000):
        clicked = self.page.evaluate(
            """() => {
                const labels = ['Refresh', 'Làm mới', 'Try again', 'Thử lại'];
                const btn = Array.from(document.querySelectorAll('button'))
                    .find(b => labels.includes((b.innerText || '').trim()));
                if (btn) {
                    btn.click();
                    return true;
                }
                return false;
            }"""
        )
        if clicked and wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)
        return clicked

    def click_explore_category(self, category_name, wait_ms=3500):
        """Click a topic chip button on TikTok's Explore page."""
        self.dismiss_modals()
        clicked = self.page.evaluate(
            """(targetName) => {
                const targetLower = targetName.toLowerCase();
                const buttons = Array.from(document.querySelectorAll('button'));
                const btn = buttons.find(b => (b.innerText || '').trim().toLowerCase() === targetLower);
                if (!btn) return false;
                btn.scrollIntoView({ behavior: 'instant', inline: 'center', block: 'nearest' });
                btn.click();
                return true;
            }""",
            category_name,
        )
        if clicked and wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)
        return clicked

    def click_user_sort_tab(self, labels, index=None, wait_ms=3500):
        """Click Latest / Popular / Oldest segmented control button on a user profile."""
        self.dismiss_modals()
        # Try matching exact button label inside TUXSegmentedControl-item first
        for label in labels:
            loc = self.page.locator("button.TUXSegmentedControl-item", has_text=label)
            if loc.count() > 0:
                try:
                    loc.first.scroll_into_view_if_needed()
                    loc.first.click()
                    if wait_ms > 0:
                        self.page.wait_for_timeout(wait_ms)
                    return True
                except Exception:
                    pass

        # Fallback: match by positional index inside TUXSegmentedControl-item
        if index is not None:
            all_btns = self.page.locator("button.TUXSegmentedControl-item")
            if all_btns.count() > index:
                try:
                    all_btns.nth(index).scroll_into_view_if_needed()
                    all_btns.nth(index).click()
                    if wait_ms > 0:
                        self.page.wait_for_timeout(wait_ms)
                    return True
                except Exception:
                    pass

        # Fallback: generic button match by label
        clicked = self.page.evaluate(
            """(labelList) => {
                const lowers = labelList.map(s => s.toLowerCase());
                const btn = Array.from(document.querySelectorAll('button'))
                    .find(b => lowers.includes((b.innerText || '').trim().toLowerCase()));
                if (!btn) return false;
                btn.scrollIntoView({ behavior: 'instant', block: 'center' });
                btn.click();
                return true;
            }""",
            list(labels),
        )
        if clicked and wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)
        return clicked

    def click_profile_section_tab(self, e2e_attr, fallback_labels, wait_ms=3500):
        """Click profile tab such as Videos, Reposts, Favorites, or Liked."""
        self.dismiss_modals()
        loc = self.page.locator(f'[data-e2e="{e2e_attr}"]')
        if loc.count() > 0:
            try:
                loc.first.scroll_into_view_if_needed()
                loc.first.click()
                if wait_ms > 0:
                    self.page.wait_for_timeout(wait_ms)
                return True
            except Exception:
                pass

        clicked = self.page.evaluate(
            """(labelList) => {
                const lowers = labelList.map(s => s.toLowerCase());
                const el = Array.from(document.querySelectorAll('[role="tab"], p, button'))
                    .find(x => lowers.includes((x.innerText || '').trim().toLowerCase()));
                if (!el) return false;
                el.click();
                return true;
            }""",
            list(fallback_labels),
        )
        if clicked and wait_ms > 0:
            self.page.wait_for_timeout(wait_ms)
        return clicked

    def collect_items(
        self,
        limit=30,
        max_scrolls=15,
        predicate=None,
        retry_refresh=True,
        wait_between_scrolls_ms=2000,
    ):
        """
        Collect deduplicated TikTok video items from intercepted API responses,
        scrolling down until `limit` items are collected or no more items arrive.
        """
        collected = []
        seen_ids = set()
        last_cursor = "0"
        has_more = True
        empty_responses = 0
        no_progress_scrolls = 0

        def consume():
            nonlocal last_cursor, has_more, empty_responses
            added = 0
            for entry in self.drain_captured():
                if predicate and not predicate(entry):
                    continue
                data = entry.get("data")
                if not isinstance(data, dict):
                    if entry.get("status") in (200, 403) and entry.get("raw_length", 0) == 0:
                        empty_responses += 1
                    continue

                if "cursor" in data:
                    last_cursor = str(data.get("cursor", last_cursor))
                if "hasMore" in data:
                    has_more = bool(data.get("hasMore"))

                items = data.get("itemList") or []
                for item in items:
                    vid = str(item.get("id", ""))
                    if vid and vid not in seen_ids:
                        seen_ids.add(vid)
                        collected.append(item)
                        added += 1
            return added

        # Wait briefly for initial responses to settle
        deadline = time.time() + 6.0
        while time.time() < deadline:
            consume()
            if collected:
                break
            self.wait(400)

        # If TikTok showed a transient error/empty feed, try Refresh once
        if not collected and retry_refresh:
            if self.click_refresh_if_present(wait_ms=4000):
                consume()

        # Scroll to load additional pages until limit is reached
        for _ in range(max_scrolls):
            if len(collected) >= limit:
                break
            if not has_more and collected:
                break

            before = len(collected)
            self.scroll_down(distance=2400, wait_ms=wait_between_scrolls_ms)
            consume()

            if len(collected) == before:
                no_progress_scrolls += 1
                if no_progress_scrolls >= 3:
                    break
            else:
                no_progress_scrolls = 0

        return {
            "itemList": collected[:limit],
            "hasMore": has_more,
            "cursor": last_cursor,
            "totalCaptured": len(collected),
            "emptyResponses": empty_responses,
        }

    def first_data(self):
        """Return parsed __UNIVERSAL_DATA_FOR_REHYDRATION__ (or SIGI_STATE fallback) from current page."""
        return extract_universal_data(self.get_page_source())

    def get_page_source(self):
        return self.page.content() if self.page else ""

    def get_cookies(self):
        return self._context.cookies() if self._context else []

    def close_browser(self):
        try:
            if self._context:
                self._context.close()
        except Exception:
            pass
        try:
            if self._browser:
                self._browser.close()
        except Exception:
            pass
        try:
            if self._pw:
                self._pw.stop()
        except Exception:
            pass
        self.page = None
        self._context = None
        self._browser = None
        self._pw = None
