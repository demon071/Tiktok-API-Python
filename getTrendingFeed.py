import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from TiktokApi import Tiktok, format_video


def main():
    parser = argparse.ArgumentParser(
        description="Get TikTok Explore / Trending videos by topic/category."
    )
    parser.add_argument(
        "-c",
        "--category",
        default="all",
        help="Topic/category name, slug, Vietnamese alias, or ID (e.g. all, comedy, games, food, technology, 104).",
    )
    parser.add_argument(
        "-l",
        "--limit",
        type=int,
        default=20,
        help="Maximum number of videos to fetch (default: 20).",
    )
    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List all available Explore categories and exit.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Show the browser window (recommended if headless mode gets empty responses).",
    )
    parser.add_argument(
        "--cookies",
        default=None,
        help="Optional path to a JSON cookies file or cookie header string.",
    )
    parser.add_argument(
        "--proxy",
        default=None,
        help="Optional proxy URL (e.g. http://host:port).",
    )
    args = parser.parse_args()

    with Tiktok(show_br=args.show, cookies=args.cookies, proxy=args.proxy) as api:
        if args.list_categories:
            categories = api.getTrendingCategories()
            print("Available TikTok Explore / Trending categories:")
            for cat in categories:
                print(f"  - {cat['slug']:<18} | ID: {cat['id']:<4} | {cat['name']}")
            return

        data = api.getTrendingFeed(category=args.category, limit=args.limit)
        cat_info = data["category"]
        items = data.get("itemList", [])
        print(
            f"Category: {cat_info['name']} (id={cat_info['id']}, slug={cat_info['slug']}) "
            f"- fetched {len(items)} video(s)"
        )
        for idx, raw_item in enumerate(items, start=1):
            v = format_video(raw_item)
            print(
                f"{idx:02d}. Video <<{v['id']}>> [@{v['author']}] "
                f"(views={v['play_count']}, likes={v['digg_count']}) <<{v['desc']}>>"
            )


if __name__ == "__main__":
    main()
