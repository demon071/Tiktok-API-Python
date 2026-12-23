# API TIKTOK in Python

Unofficial TikTok Web API in Python using **Playwright** response interception and `__UNIVERSAL_DATA_FOR_REHYDRATION__` parsing.

## Features
- **Trending / Explore Feed by Topic** (`getTrendingFeed`): supports all TikTok Explore categories (`All`, `Trending`, `Shows`, `Comedy`, `Anime & Comics`, `Games`, `Daily Life`, `Sports`, `Education`, `Food`, `Society`, `Relationship`, `Beauty Care`, `Animals`, `Cars`, `Family`, `Outfit`, `Technology`, `Drama`, `Fitness & Health`, `Singing & Dancing`, `Lipsync`) by English name, slug, Vietnamese alias, or numeric category ID.
- **User Feed with Sorting** (`getUserFeed`): supports TikTok's native sort tabs:
  - `latest` / `mới nhất` (`post_item_list_request_type=0`)
  - `popular` / `phổ biến nhất` (`post_item_list_request_type=1`)
  - `oldest` / `cũ nhất` (`post_item_list_request_type=2`)
- **Hashtag / Challenge Feed** (`getChallengeFeed`)
- **Music / Sound Feed** (`getMusicFeed`)
- **User Secondary Tabs** (`getUserFavorite`): `reposts`, `liked` (if public), `favorites`
- **Metadata Info** (`getInfoUser`, `getInfoVideo`, `getInfoChallenge`, `getInfoMusic`)

## Install
```bash
git clone https://github.com/demon071/Tiktok-API-Python.git
cd Tiktok-API-Python
pip install -r requirements.txt
playwright install chromium
```
> Note: By default, the browser uses your installed Google Chrome (`channel="chrome"`) and automatically falls back to Playwright's bundled Chromium.

## Usage

### 1. Trending / Explore Feed by Topic
List all available categories:
```bash
python3 getTrendingFeed.py --list-categories
```

Fetch videos by category (English, slug, Vietnamese, or ID):
```bash
python3 getTrendingFeed.py --category comedy --limit 20 --show
python3 getTrendingFeed.py --category "ẩm thực" --limit 20 --show
python3 getTrendingFeed.py --category 103 --limit 20 --show
```

In Python:
```python
from TiktokApi import Tiktok, format_video

with Tiktok(show_br=True) as api:
    categories = api.getTrendingCategories()
    data = api.getTrendingFeed(category="games", limit=20)
    for item in data["itemList"]:
        v = format_video(item)
        print(v["id"], v["author"], v["play_count"], v["desc"])
```

### 2. User Feed (Latest / Popular / Oldest)
```bash
python3 getUserFeed.py --username tiktok --sort latest --limit 20 --show
python3 getUserFeed.py --username tiktok --sort popular --limit 20 --show
python3 getUserFeed.py --username tiktok --sort oldest --limit 20 --show
# Vietnamese aliases are also supported:
python3 getUserFeed.py --username tiktok --sort "phổ biến nhất" --limit 20 --show
```

In Python:
```python
from TiktokApi import Tiktok

with Tiktok(show_br=True) as api:
    latest = api.getUserFeed(username="tiktok", sort_by="latest", limit=20)
    popular = api.getUserFeed(username="tiktok", sort_by="popular", limit=20)
    oldest = api.getUserFeed(username="tiktok", sort_by="oldest", limit=20)
```

### 3. Hashtag / Challenge Feed
```bash
python3 getChallengeFeed.py --tag funny --limit 20 --show
```

### 4. Music / Sound Feed
```bash
python3 getMusicFeed.py --music 6747751045713201926 --limit 20 --show
```

### 5. User Info & Reposts / Liked / Favorites
```bash
python3 getUserFavorite.py --username tiktok --tab reposts --limit 20 --show
```

## Notes
- Running with `--show` (`show_br=True`) is recommended because TikTok often returns fewer `403`/empty responses to headed Chrome than headless mode. On Linux servers without a display, you can run `xvfb-run -a python3 getTrendingFeed.py --show`.
- For `/api/post/item_list/` (`getUserFeed`), TikTok may return empty responses on datacenter/cloud IPs without cookies. Passing `--cookies path/to/cookies.json`, using `user_data_dir`, or running from a residential IP improves reliability.

### Buy me a Coffee

[Buy me a Coffee](https://www.buymeacoffee.com/demon071)

[Paypal](https://paypal.me/demon071)

### Contact
[Telegram](https://t.me/demon071)
