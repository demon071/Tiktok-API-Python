import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from TiktokApi import Tiktok, format_video


def main():
    parser = argparse.ArgumentParser(description="Get TikTok videos by hashtag/challenge.")
    parser.add_argument(
        "-t",
        "--tag",
        default="funny",
        help="Hashtag name without '#' (default: funny).",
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
        data = api.getChallengeFeed(challenge=args.tag, limit=args.limit)
        items = data.get("itemList", [])
        print(f"Hashtag: #{data['challenge']} - fetched {len(items)} video(s)")
        for idx, raw_item in enumerate(items, start=1):
            v = format_video(raw_item)
            print(
                f"{idx:02d}. Video <<{v['id']}>> [@{v['author']}] "
                f"(views={v['play_count']}, likes={v['digg_count']}) <<{v['desc']}>>"
            )


if __name__ == "__main__":
    main()