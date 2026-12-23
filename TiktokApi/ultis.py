import json
import re
from urllib.parse import urlparse, parse_qs, urlencode

from .constants import EXPLORE_CATEGORIES, USER_FEED_SORT_MODES


def parse_query(url):
    result = urlparse(url)
    query = result.query
    query_dict = parse_qs(query)
    return {k: v[0] for k, v in query_dict.items()}


def process_browser_log_entry(entry):
    return json.loads(entry["message"])["message"]


def set_url(domain, _dict):
    path = urlencode(_dict)
    return f"{domain}?{path}"


def get_param_url(_dict):
    return urlencode(_dict)


def extract_universal_data(html):
    """Extract JSON payload from TikTok's __UNIVERSAL_DATA_FOR_REHYDRATION__ script tag."""
    if not html:
        return None
    match = re.search(
        r'<script[^>]+id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
        html,
        re.DOTALL,
    )
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return None

    # Fallback for older SIGI_STATE markup if ever returned
    sigi = re.search(
        r'<script[^>]+id="SIGI_STATE"[^>]*>(.*?)</script>',
        html,
        re.DOTALL,
    ) or re.search(
        r"window\['SIGI_STATE'\]=(.*?);window\['SIGI_RETRY'\]",
        html,
        re.DOTALL,
    )
    if sigi:
        try:
            return json.loads(sigi.group(1))
        except json.JSONDecodeError:
            return None
    return None


def resolve_explore_category(category="all", live_categories=None):
    """
    Resolve a category name, slug, Vietnamese alias, or numeric categoryType ID
    into a dict: {'id': int, 'name': str, 'slug': str}.
    """
    if category is None or str(category).strip() == "":
        category = "all"

    raw = str(category).strip()
    lower = raw.lower()

    # Check numeric category ID
    if raw.isdigit():
        cat_id = int(raw)
        for cat in EXPLORE_CATEGORIES:
            if cat["id"] == cat_id:
                return {"id": cat["id"], "name": cat["name"], "slug": cat["slug"]}
        if live_categories:
            for cat in live_categories:
                if int(cat.get("id", -1)) == cat_id:
                    return {
                        "id": cat_id,
                        "name": cat.get("name", str(cat_id)),
                        "slug": cat.get("slug", str(cat_id)),
                    }
        return {"id": cat_id, "name": str(cat_id), "slug": str(cat_id)}

    # Match against known categories & aliases
    for cat in EXPLORE_CATEGORIES:
        if lower == cat["name"].lower() or lower == cat["slug"].lower() or lower in cat["aliases"]:
            return {"id": cat["id"], "name": cat["name"], "slug": cat["slug"]}

    # Match against live categories fetched from TikTok
    if live_categories:
        for cat in live_categories:
            if lower == str(cat.get("name", "")).lower() or lower == str(cat.get("slug", "")).lower():
                return {
                    "id": int(cat["id"]),
                    "name": cat["name"],
                    "slug": cat.get("slug", lower.replace(" ", "_")),
                }

    valid = ", ".join(f"{c['slug']} ({c['name']})" for c in EXPLORE_CATEGORIES)
    raise ValueError(f"Unknown Explore category '{category}'. Supported categories: {valid}")


def resolve_user_sort(sort_by="latest"):
    """
    Resolve a user feed sort option ('latest', 'popular', 'oldest', Vietnamese labels, or 0/1/2)
    into a normalized tuple: (canonical_key, config_dict).
    """
    if sort_by is None or str(sort_by).strip() == "":
        sort_by = "latest"

    lower = str(sort_by).strip().lower()
    for key, cfg in USER_FEED_SORT_MODES.items():
        if lower == key or lower in cfg["aliases"]:
            return key, cfg

    raise ValueError(
        f"Unknown sort_by '{sort_by}'. Supported values: "
        "'latest' (Mới nhất), 'popular' (Phổ biến nhất), 'oldest' (Cũ nhất)."
    )


def format_video(item):
    """Return a normalized summary dict from a raw TikTok video item."""
    author = item.get("author") or {}
    stats = item.get("stats") or {}
    music = item.get("music") or {}
    video_id = str(item.get("id", ""))
    unique_id = author.get("uniqueId", "")
    url = f"https://www.tiktok.com/@{unique_id}/video/{video_id}" if unique_id and video_id else ""
    return {
        "id": video_id,
        "desc": item.get("desc", ""),
        "create_time": item.get("createTime", 0),
        "author": unique_id,
        "author_nickname": author.get("nickname", ""),
        "url": url,
        "play_count": stats.get("playCount", 0),
        "digg_count": stats.get("diggCount", 0),
        "comment_count": stats.get("commentCount", 0),
        "share_count": stats.get("shareCount", 0),
        "collect_count": stats.get("collectCount", 0),
        "category_type": item.get("CategoryType"),
        "music_title": music.get("title", ""),
        "music_id": str(music.get("id", "")),
    }
