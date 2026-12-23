import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from TiktokApi import Tiktok, format_video


def main():
    parser = argparse.ArgumentParser(
        description="Get TikTok User Feed videos sorted by Latest, Popular, or Oldest."
    )
    parser.add_argument(
        "-u",
        "--username",
        default="tiktok",
        help="TikTok username (default: tiktok).",
    )
    parser.add_argument(
        "-s",
        "--sort",
        default="latest",
        help="Sort order: latest (Mới nhất), popular (Phổ biến nhất), or oldest (Cũ nhất).",
    )
    parser.add_argument(
        "-l",
        "--limit",
        type=int,
        default=20,
        help="Maximum number of videos to fetch (default: 20).",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Show the browser window (recommended on residential machines / to solve verification if prompted).",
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
        data = api.getUserFeed(
            username=args.username,
            sort_by=args.sort,
            limit=args.limit,
        )
        items = data.get("itemList", [])
        print(
            f"User: @{data['username']} | Sort: {data['sort_by']} "
            f"(request_type={data['request_type']}) - fetched {len(items)} video(s)"
        )
        if not items and data.get("emptyResponses", 0) > 0:
            print(
                "Note: TikTok returned empty responses for /api/post/item_list/ "
                "(common on datacenter IPs without cookies). Try running with --show, "
                "--cookies, or a residential proxy."
            )
        for idx, raw_item in enumerate(items, start=1):
            v = format_video(raw_item)
            print(
                f"{idx:02d}. Video <<{v['id']}>> "
                f"(views={v['play_count']}, likes={v['digg_count']}, time={v['create_time']}) "
                f"<<{v['desc']}>>"
            )


if __name__ == "__main__":
    main()