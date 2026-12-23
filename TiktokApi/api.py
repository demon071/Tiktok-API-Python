import time
import urllib.request
from urllib.parse import quote

from .browser import Browser
from .constants import DEFAULT_USER_AGENT, EXPLORE_CATEGORIES, USER_FEED_SORT_MODES
from .ultis import (
    extract_universal_data,
    format_video,
    resolve_explore_category,
    resolve_user_sort,
)

try:
    import requests as _requests
except ImportError:
    _requests = None


class Tiktok:
    """Unofficial TikTok Web API client using Playwright response interception & SSR parsing."""

    BASE_URL = "https://www.tiktok.com"

    def __init__(
        self,
        show_br=False,
        proxy=None,
        cookies=None,
        user_data_dir=None,
        locale="en-US",
        channel="chrome",
    ):
        self.show_br = show_br
        self.proxy = proxy
        self.cookies = cookies
        self.user_data_dir = user_data_dir
        self.locale = locale
        self.channel = channel
        self.browser = None
        self._live_categories = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.closeBrowser()

    def _http_get(self, url, timeout=15):
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "User-Agent": DEFAULT_USER_AGENT,
        }
        if _requests is not None:
            proxies = None
            if isinstance(self.proxy, str) and self.proxy:
                proxies = {"http": self.proxy, "https": self.proxy}
            resp = _requests.get(url, headers=headers, timeout=timeout, proxies=proxies)
            resp.raise_for_status()
            return resp.text
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")

    def openBrowser(
        self,
        url=None,
        show_br=None,
        proxy=None,
        cookies=None,
        user_data_dir=None,
    ):
        """Open (or reuse) the Playwright browser instance."""
        if show_br is None:
            show_br = self.show_br
        if proxy is None:
            proxy = self.proxy
        if cookies is None:
            cookies = self.cookies
        if user_data_dir is None:
            user_data_dir = self.user_data_dir

        if self.browser is not None and self.browser.page is not None:
            if url:
                self.browser.goto(url)
            return self.browser

        self.browser = Browser(
            url=url or f"{self.BASE_URL}/explore?lang=en",
            show_br=show_br,
            proxy=proxy,
            cookies=cookies,
            user_data_dir=user_data_dir,
            locale=self.locale,
            channel=self.channel,
        )
        self.browser.launch_browser(navigate=bool(url))
        return self.browser

    def _ensure_browser(self, show_br=None):
        if self.browser is None or self.browser.page is None:
            self.openBrowser(url=None, show_br=show_br)
        return self.browser

    def closeBrowser(self):
        if self.browser is not None:
            self.browser.close_browser()
            self.browser = None

    # ------------------------------------------------------------------
    # Explore / Trending Feed (by topic/category)
    # ------------------------------------------------------------------

    def getTrendingCategories(self, refresh=False):
        """
        Return the list of available TikTok Explore / Trending categories.
        Fetches live categories from TikTok's Explore page and merges with built-in aliases.
        """
        if self._live_categories is not None and not refresh:
            return list(self._live_categories)

        categories = []
        known_by_id = {c["id"]: c for c in EXPLORE_CATEGORIES}
        seen_ids = set()

        try:
            html = self._http_get(f"{self.BASE_URL}/explore?lang=en")
            data = extract_universal_data(html) or {}
            scope = data.get("__DEFAULT_SCOPE__", {})
            cat_block = scope.get("webapp.explore.categoryList", {})
            for item in cat_block.get("categoryList", []):
                cid = int(item.get("Type"))
                name = item.get("Name", str(cid))
                known = known_by_id.get(cid)
                categories.append(
                    {
                        "id": cid,
                        "name": name,
                        "slug": known["slug"] if known else name.lower().replace(" & ", "_").replace(" ", "_"),
                        "aliases": known["aliases"] if known else [name.lower()],
                    }
                )
                seen_ids.add(cid)
        except Exception:
            pass

        # Ensure built-in categories (such as Trending=125 or fallback if HTTP failed) are included
        for c in EXPLORE_CATEGORIES:
            if c["id"] not in seen_ids:
                categories.append(dict(c))
                seen_ids.add(c["id"])

        self._live_categories = categories
        return list(categories)

    def getTrendingFeed(
        self,
        category="all",
        limit=30,
        max_scrolls=15,
        show_br=None,
    ):
        """
        Fetch TikTok Explore / Trending videos for a specific topic/category.

        Args:
            category: Category name, slug, Vietnamese alias, or numeric categoryType ID.
                      Examples: 'all', 'trending', 'comedy', 'games', 'sports', 'food',
                      'technology', 'singing_dancing', 'ẩm thực', 'công nghệ', 104, 103.
            limit: Maximum number of videos to return.
            max_scrolls: Maximum scroll iterations for pagination.
            show_br: Override browser visibility (True = headed Chrome, False = headless).

        Returns:
            dict with keys: category, itemList, hasMore, cursor, totalCaptured, emptyResponses.
        """
        live_cats = self.getTrendingCategories()
        resolved = resolve_explore_category(category, live_categories=live_cats)
        cat_id = str(resolved["id"])
        cat_name = resolved["name"]

        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/explore/item_list/"])

        current_url = br.page.url or ""
        on_explore = "/explore" in current_url
        if not on_explore:
            br.goto(f"{self.BASE_URL}/explore?lang=en", wait_ms=4000)

        if cat_id != "120" or on_explore:
            # Clear responses from the default 'All' tab before clicking the requested topic
            if cat_id != "120":
                br.clear_captured()
            clicked = br.click_explore_category(cat_name, wait_ms=3500)
            if not clicked and cat_id != "120":
                # Reload /explore once in case the chip list hadn't finished hydrating
                br.goto(f"{self.BASE_URL}/explore?lang=en", wait_ms=4000)
                br.clear_captured()
                br.click_explore_category(cat_name, wait_ms=3500)

        result = br.collect_items(
            limit=limit,
            max_scrolls=max_scrolls,
            predicate=lambda entry: entry["query"].get("categoryType") == cat_id,
        )
        result["category"] = resolved
        return result

    # ------------------------------------------------------------------
    # User Profile Feed (Latest / Popular / Oldest)
    # ------------------------------------------------------------------

    def getUserFeed(
        self,
        username="",
        user_url="",
        sort_by="latest",
        limit=30,
        max_scrolls=15,
        show_br=None,
    ):
        """
        Fetch videos from a TikTok user's profile with native sorting.

        Args:
            username: TikTok username (with or without leading '@').
            user_url: Optional full profile URL (overrides `username`).
            sort_by: 'latest' (Mới nhất), 'popular' (Phổ biến nhất), or 'oldest' (Cũ nhất).
                     Also accepts 'mới nhất', 'phổ biến nhất', 'cũ nhất', or '0'/'1'/'2'.
            limit: Maximum number of videos to return.
            max_scrolls: Maximum scroll iterations for pagination.
            show_br: Override browser visibility.

        Returns:
            dict with keys: username, sort_by, request_type, itemList, hasMore, cursor,
            totalCaptured, emptyResponses.
        """
        if not username and not user_url:
            raise ValueError("Either 'username' or 'user_url' is required.")

        clean_username = username.lstrip("@").strip()
        target_url = user_url or f"{self.BASE_URL}/@{quote(clean_username)}?lang=en"
        sort_key, sort_cfg = resolve_user_sort(sort_by)
        expected_req_type = sort_cfg["request_type"]

        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/post/item_list/"])
        br.goto(target_url, wait_ms=4500)

        if sort_key == "latest":
            predicate = lambda entry: entry["query"].get("post_item_list_request_type", "0") in ("", "0")
        else:
            br.clear_captured()
            clicked = br.click_user_sort_tab(
                labels=sort_cfg["labels"],
                index=sort_cfg["index"],
                wait_ms=4000,
            )
            if not clicked:
                # Wait briefly and retry clicking once
                br.wait(2000)
                br.click_user_sort_tab(
                    labels=sort_cfg["labels"],
                    index=sort_cfg["index"],
                    wait_ms=4000,
                )
            predicate = lambda entry: entry["query"].get("post_item_list_request_type") == expected_req_type

        result = br.collect_items(
            limit=limit,
            max_scrolls=max_scrolls,
            predicate=predicate,
        )
        result["username"] = clean_username
        result["sort_by"] = sort_key
        result["request_type"] = expected_req_type
        return result

    # ------------------------------------------------------------------
    # User Profile Secondary Tabs (Liked / Reposts / Favorites)
    # ------------------------------------------------------------------

    def getUserFavorite(
        self,
        username="",
        tab="liked",
        limit=30,
        max_scrolls=15,
        show_br=None,
    ):
        """
        Fetch videos from a user's secondary profile tab:
        - tab='liked': Liked videos (/api/favorite/item_list/) if public
        - tab='reposts': Reposted videos (/api/repost/item_list/)
        - tab='favorites': Favorites/Collections (/api/user/collection_list/)
        """
        if not username:
            raise ValueError("'username' is required.")

        clean_username = username.lstrip("@").strip()
        tab_key = str(tab or "liked").strip().lower()
        tab_map = {
            "liked": ("liked-tab", ["Liked", "Đã thích"], ["/api/favorite/item_list/"]),
            "reposts": ("repost-tab", ["Reposts", "Đăng lại"], ["/api/repost/item_list/"]),
            "repost": ("repost-tab", ["Reposts", "Đăng lại"], ["/api/repost/item_list/"]),
            "favorites": ("favorites-tab", ["Favorites", "Yêu thích"], ["/api/user/collection_list/", "/api/user/collect/item_list/"]),
        }
        if tab_key not in tab_map:
            raise ValueError("tab must be one of: 'liked', 'reposts', 'favorites'.")

        e2e_attr, labels, patterns = tab_map[tab_key]
        br = self._ensure_browser(show_br=show_br)
        br.start_capture(patterns)
        br.goto(f"{self.BASE_URL}/@{quote(clean_username)}?lang=en", wait_ms=4000)

        # Reposts is often preloaded on profile load; click the tab to ensure it loads
        br.click_profile_section_tab(e2e_attr, labels, wait_ms=3500)
        result = br.collect_items(limit=limit, max_scrolls=max_scrolls)
        result["username"] = clean_username
        result["tab"] = tab_key
        return result

    # ------------------------------------------------------------------
    # Hashtag / Challenge Feed
    # ------------------------------------------------------------------

    def getChallengeFeed(
        self,
        challenge="",
        limit=30,
        max_scrolls=15,
        show_br=None,
    ):
        """Fetch videos for a hashtag/challenge via TikTok's /api/challenge/item_list/."""
        if not challenge:
            raise ValueError("'challenge' (hashtag name) is required.")

        clean_tag = challenge.lstrip("#").strip()
        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/challenge/item_list/"])
        br.goto(f"{self.BASE_URL}/tag/{quote(clean_tag)}?lang=en", wait_ms=4500)

        result = br.collect_items(limit=limit, max_scrolls=max_scrolls)
        result["challenge"] = clean_tag
        return result

    # ------------------------------------------------------------------
    # Music Feed
    # ------------------------------------------------------------------

    def getMusicFeed(
        self,
        music="",
        music_url="",
        limit=30,
        max_scrolls=15,
        show_br=None,
    ):
        """
        Fetch videos using a specific TikTok sound/music ID or full music URL
        via TikTok's /api/music/item_list/.
        """
        if not music and not music_url:
            raise ValueError("Either 'music' (music ID) or 'music_url' is required.")

        if music_url:
            target_url = music_url
        else:
            raw = str(music).strip()
            if raw.startswith("http://") or raw.startswith("https://"):
                target_url = raw
            else:
                target_url = f"{self.BASE_URL}/music/original-sound-{quote(raw)}?lang=en"

        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/music/item_list/"])
        br.goto(target_url, wait_ms=4500)

        result = br.collect_items(limit=limit, max_scrolls=max_scrolls)
        result["music"] = music or music_url
        return result

    # ------------------------------------------------------------------
    # Metadata / Info Endpoints (__UNIVERSAL_DATA_FOR_REHYDRATION__ & API)
    # ------------------------------------------------------------------

    def getInfoUser(self, username="", user_url="", use_browser=False):
        """Fetch user profile metadata from __UNIVERSAL_DATA_FOR_REHYDRATION__."""
        if not username and not user_url:
            raise ValueError("Either 'username' or 'user_url' is required.")
        clean_username = username.lstrip("@").strip()
        url = user_url or f"{self.BASE_URL}/@{quote(clean_username)}?lang=en"

        if use_browser:
            br = self._ensure_browser()
            br.goto(url, wait_ms=3000)
            html = br.get_page_source()
        else:
            html = self._http_get(url)

        data = extract_universal_data(html)
        if not data:
            return False
        scope = data.get("__DEFAULT_SCOPE__", {})
        detail = scope.get("webapp.user-detail")
        if detail:
            return detail
        return data.get("UserModule", False)

    def getInfoVideo(self, url="", use_browser=False):
        """Fetch video metadata from __UNIVERSAL_DATA_FOR_REHYDRATION__."""
        if not url:
            raise ValueError("'url' is required.")

        if use_browser:
            br = self._ensure_browser()
            br.goto(url, wait_ms=3000)
            html = br.get_page_source()
        else:
            html = self._http_get(url)

        data = extract_universal_data(html)
        if not data:
            return False
        scope = data.get("__DEFAULT_SCOPE__", {})
        detail = scope.get("webapp.video-detail")
        if detail and "itemInfo" in detail:
            return detail["itemInfo"].get("itemStruct", detail)
        return False

    def getInfoChallenge(self, challenge="", show_br=None):
        """Fetch hashtag metadata via /api/challenge/detail/."""
        if not challenge:
            raise ValueError("'challenge' is required.")
        clean_tag = challenge.lstrip("#").strip()
        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/challenge/detail/"])
        br.goto(f"{self.BASE_URL}/tag/{quote(clean_tag)}?lang=en", wait_ms=4000)

        deadline = time.time() + 5.0
        while time.time() < deadline:
            for entry in br.drain_captured():
                if isinstance(entry.get("data"), dict) and entry["data"]:
                    return entry["data"]
            br.wait(300)
        return False

    def getInfoMusic(self, music="", music_url="", show_br=None):
        """Fetch music/sound metadata via /api/music/detail/."""
        if not music and not music_url:
            raise ValueError("Either 'music' or 'music_url' is required.")
        target_url = music_url or f"{self.BASE_URL}/music/original-sound-{quote(str(music).strip())}?lang=en"
        br = self._ensure_browser(show_br=show_br)
        br.start_capture(["/api/music/detail/"])
        br.goto(target_url, wait_ms=4000)

        deadline = time.time() + 5.0
        while time.time() < deadline:
            for entry in br.drain_captured():
                if isinstance(entry.get("data"), dict) and entry["data"]:
                    return entry["data"]
            br.wait(300)
        return False

    @staticmethod
    def formatVideo(item):
        """Format a raw TikTok video item into a concise summary dict."""
        return format_video(item)
