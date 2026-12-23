import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from TiktokApi import Tiktok, format_video


def main():
    parser = argparse.ArgumentParser(
        description="Get TikTok user info and secondary profile tabs (liked, reposts, favorites)."
    )
    parser.add_argument(
        "-u",
        "--username",
        default="tiktok",
        help="TikTok username (default: tiktok).",
    )
    parser.add_argument(
        "--tab",
        default="reposts",
        choices=["liked", "reposts", "favorites"],
        help="Profile tab to fetch (default: reposts).",
    )
    parser.add_argument(
        "-l",
        "--limit",
        type=int,
        default=20,
        help="Maximum number of videos to fetch (default: 20).",
    )
    parser.add_argument("--show", action="store_true", help="Show the browser window.")
    parser.add_argument("--cookies", default=None, help="Optional cookies JSON file or string.")
    parser.add_argument("--proxy", default=None, help="Optional proxy URL.")
    args = parser.parse_args()

    with Tiktok(show_br=args.show, cookies=args.cookies, proxy=args.proxy) as api:
        info = api.getInfoUser(username=args.username)
        if info and isinstance(info, dict) and "userInfo" in info:
            user = info["userInfo"].get("user", {})
            stats = info["userInfo"].get("stats", {})
            print(
                f"User Info: @{user.get('uniqueId')} ({user.get('nickname')}) | "
                f"Followers: {stats.get('followerCount')} | Videos: {stats.get('videoCount')}"
            )

        data = api.getUserFavorite(username=args.username, tab=args.tab, limit=args.limit)
        items = data.get("itemList", [])
        print(f"Tab '{args.tab}' for @{data['username']} - fetched {len(items)} video(s)")
        for idx, raw_item in enumerate(items, start=1):
            v = format_video(raw_item)
            print(
                f"{idx:02d}. Video <<{v['id']}>> [@{v['author']}] "
                f"(views={v['play_count']}, likes={v['digg_count']}) <<{v['desc']}>>"
            )


if __name__ == "__main__":
    main()