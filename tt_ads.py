"""TikTok Ads Library data in Python: ads by keyword, all ads of an advertiser, and alerts on new competitor ads.

Gets the data through the Apify Actor data_xplorer/tiktok-ads-library-fast, so there is no TikTok
account, no research API approval and no login to manage. Covers every country of the TikTok Ads
Library (EU and EEA countries, Switzerland, Turkey and the United Kingdom).

Examples:
    python tt_ads.py search "running shoes" --region FR --max 50
    python tt_ads.py advertiser "Netflix International B.V." --region FR --details
    python tt_ads.py search "https://library.tiktok.com/ads?region=FR&adv_name=nike&query_type=1"
    python tt_ads.py watch "Netflix International B.V." --region FR
"""
import argparse
import csv
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests
from apify_client import ApifyClient

ACTOR = "data_xplorer/tiktok-ads-library-fast"
FIELDS = ["adId", "advertiser", "title", "firstShown", "lastShown", "daysRunning", "audienceMin", "audienceMax",
          "objective", "callToAction", "landingUrl", "regions", "videos", "images", "adUrl"]
STATUS = {"active": "1", "all": "0", "inactive": "2"}
AD_TYPE = {"all": "0", "video": "1", "image": "2", "text": "3"}


def run_actor(run_input):
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(run_input=run_input, logger=None)
    if run.get("statusMessage"):
        print(run["statusMessage"])
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def query_input(query, kind):
    """The Actor takes one query per run: a keyword, an advertiser name, or a TikTok Ads Library link."""
    if query.startswith("http"):
        return {"queryType": "url", "query": query}
    if kind == "advertiser" and query.isdigit() and len(query) >= 15:
        return {"queryType": "2", "query": "", "advertiserBizId": query}
    return {"queryType": "1" if kind == "keyword" else "2", "query": query}


def run_queries(args, queries, kind, extra=None):
    since = args.since or (date.today() - timedelta(days=365)).isoformat()
    base = {
        "region": args.region,
        "startDate": since,
        "adStatus": STATUS[args.status],
        "adType": AD_TYPE[args.type],
        "maxAds": args.max,
        "fetchDetails": args.details,
        **(extra or {}),
    }
    ads = []
    for query in queries:
        found = run_actor({**base, **query_input(query, kind)})
        print(f"{len(found)} ads for {query[:80]}")
        ads += found
    return ads


def _merged(items):
    """The Actor returns some fields as a list of one-key objects. Merge them into one dict."""
    out = {}
    for item in items or []:
        if isinstance(item, dict):
            out.update(item)
    return out


def flat(ad):
    """One CSV row per ad, with the ad's public TikTok Ads Library link."""
    dates = _merged(ad.get("Ad Dates"))
    details = _merged(ad.get("Ad Details"))
    audience = ad.get("Ad Audience") or {}
    media = [m.split(": ", 1)[-1] for m in ad.get("Ad Media") or [] if isinstance(m, str)]
    targeting = ad.get("Ad Targeting") or {}
    row = {
        "adId": ad.get("AD ID"),
        "advertiser": ad.get("Advertiser Name"),
        "title": ad.get("Ad Title"),
        "firstShown": dates.get("FirstShown"),
        "lastShown": dates.get("LastShown"),
        "daysRunning": details.get("Days Running"),
        "audienceMin": audience.get("min"),
        "audienceMax": audience.get("max"),
        "objective": details.get("Advertising Objective"),
        "callToAction": details.get("Call To Action"),
        "landingUrl": details.get("External URL"),
        "regions": " ".join(targeting.get("regions") or []),
        "videos": " ".join(u for u, m in zip(media, ad.get("Ad Media") or []) if m.startswith("Video")),
        "images": " ".join(u for u, m in zip(media, ad.get("Ad Media") or []) if m.startswith("Image"))
                  or ad.get("AD Preview"),
        "adUrl": ad.get("Ad Detail URL") or f"https://library.tiktok.com/ads/detail/?ad_id={ad.get('AD ID')}",
    }
    return {k: "" if v is None else str(v).replace("\n", " ") for k, v in row.items()}


def write_csv(path, ads):
    with Path(path).open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(flat(ad) for ad in ads)
    print(f"{len(ads)} ads written to {path}")


def notify(text):
    """Telegram message if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID are set, console otherwise."""
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print(text)
        return
    requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                  json={"chat_id": chat, "text": text, "disable_web_page_preview": True}, timeout=30)


def summary(ads):
    counts = {}
    for ad in ads:
        name = ad.get("Advertiser Name") or "?"
        counts[name] = counts.get(name, 0) + 1
    print(f"{len(ads)} ads. Top advertisers:")
    for name, n in sorted(counts.items(), key=lambda kv: -kv[1])[:10]:
        print(f"  {n:>4}  {name}")


def search(args):
    """Ads that match keywords (or a pasted TikTok Ads Library link), one run per keyword."""
    ads = run_queries(args, args.keywords, "keyword")
    summary(ads)
    write_csv(args.out, ads)


def advertiser(args):
    """All ads of one or more advertisers, by exact name or business ID."""
    ads = run_queries(args, args.advertisers, "advertiser")
    summary(ads)
    write_csv(args.out, ads)


def watch(args):
    """Alert on ads that were not there in earlier runs, for each watched advertiser."""
    history = Path(args.out)
    first_run = not history.exists()
    seen = set()
    if not first_run:
        with history.open() as fh:
            seen = {row["adId"] for row in csv.DictReader(fh)}

    # The Actor sorts by last shown date, newest first, so a limit of N ads covers the latest launches.
    args.details = True  # the ad text comes with the details
    ads = run_queries(args, args.advertisers, "advertiser")
    new = [ad for ad in ads if str(ad.get("AD ID")) not in seen]
    new = list({str(ad.get("AD ID")): ad for ad in new}.values())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")

    if not first_run:
        for ad in new[:args.alert_max]:
            row = flat(ad)
            notify(f"New TikTok ad from {row['advertiser']} (first shown {row['firstShown']}):\n"
                   f"{row['title'][:200] or '(no text)'}\n{row['adUrl']}")
        if len(new) > args.alert_max:
            notify(f"... and {len(new) - args.alert_max} more new ads. See {history}.")
        print(f"{len(ads)} ads checked, {len(new)} new.")
    else:
        print(f"First run: {len(new)} ads saved as the starting point. Next runs alert on new ones.")

    with history.open("a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["firstSeenAt"] + FIELDS)
        if first_run:
            writer.writeheader()
        for ad in new:
            writer.writerow({"firstSeenAt": now, **flat(ad)})


def main():
    parser = argparse.ArgumentParser(description="TikTok Ads Library data in Python, via Apify.")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p, out, max_ads):
        p.add_argument("--region", default="all", help="country code (FR, DE, GB, ES...), all for every country")
        p.add_argument("--status", default="active", choices=list(STATUS))
        p.add_argument("--type", default="all", choices=list(AD_TYPE), help="ad format")
        p.add_argument("--since", help="first date, YYYY-MM-DD (default: one year ago, the library limit)")
        p.add_argument("--max", type=int, default=max_ads, help="max ads per keyword or advertiser")
        p.add_argument("--details", action="store_true",
                       help="add targeting, reach by country, objective, landing page and advertiser profile")
        p.add_argument("--out", default=out)

    p = sub.add_parser("search", help="ads that match one or more keywords, or a TikTok Ads Library link")
    p.add_argument("keywords", nargs="+")
    common(p, "ads.csv", 100)
    p.set_defaults(func=search)

    p = sub.add_parser("advertiser", help="all ads of advertisers, by exact name or business ID")
    p.add_argument("advertisers", nargs="+", help='exact advertiser names ("Netflix International B.V.") or IDs')
    common(p, "ads.csv", 100)
    p.set_defaults(func=advertiser)

    p = sub.add_parser("watch", help="alert on new ads of competitor advertisers")
    p.add_argument("advertisers", nargs="+", help='exact advertiser names ("Netflix International B.V.") or IDs')
    p.add_argument("--alert-max", type=int, default=5, help="max alert messages per run")
    common(p, "ads_history.csv", 100)
    p.set_defaults(func=watch)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
