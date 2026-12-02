# TikTok Ads Library API for Python

Get TikTok ads from the TikTok Ads Library (library.tiktok.com) in Python: search ads by keyword, get every ad of an advertiser, and get a Telegram alert when a competitor launches a new ad on TikTok. Results go to CSV, with targeting, reach by country, landing pages and links to the videos.

TikTok's official Commercial Content API is only open to approved researchers and needs a developer application. This script gets the data through the [TikTok Ads Library FAST](https://apify.com/data_xplorer/tiktok-ads-library-fast?fpr=6vi1cs) Actor on Apify instead: no TikTok account, no application, no login and no cookies.

> Click **Watch > Custom > Releases** at the top of this page to be notified when the Actor gets new features. See the [changelog](CHANGELOG.md).

## Video

[![TikTok Ads Library Scraper](https://img.youtube.com/vi/XTWKV4W9c00/maxresdefault.jpg)](https://www.youtube.com/watch?v=XTWKV4W9c00)

*Video: how the TikTok Ads Library Actor works.*

## What you can do

| Task | Command | Output |
| --- | --- | --- |
| Ads that match a keyword | `python tt_ads.py search "running shoes" --region FR` | `ads.csv` |
| All ads of an advertiser | `python tt_ads.py advertiser "Netflix International B.V." --region FR` | `ads.csv` |
| Ads from a TikTok Ads Library link | `python tt_ads.py search "https://library.tiktok.com/ads?..."` | `ads.csv` |
| Alert when a competitor launches a new ad | `python tt_ads.py watch "Netflix International B.V." --region FR` | Telegram message |

## Quick start

You need Python 3.9+ and an [Apify](https://apify.com?fpr=6vi1cs) account (the free plan includes monthly credits).

```bash
git clone https://github.com/dataxplore19/tiktok-ads-library-api-python.git
cd tiktok-ads-library-api-python
pip install -r requirements.txt
export APIFY_TOKEN="your_apify_token"
python tt_ads.py search "running shoes" --region FR --max 50
```

Telegram alerts are optional. Without these two variables, alerts are printed to the console.

```bash
export TELEGRAM_TOKEN="your_bot_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

## Get all ads of an advertiser

Type the advertiser name exactly as it appears in the TikTok Ads Library:

```bash
python tt_ads.py advertiser "Netflix International B.V." --region FR --max 10 --details
```

```
10 ads for Netflix International B.V.
10 ads. Top advertisers:
    10  Netflix International B.V.
10 ads written to ads.csv
```

`ads.csv` has one row per ad:

```csv
adId,advertiser,title,firstShown,lastShown,daysRunning,audienceMin,audienceMax,objective,callToAction,landingUrl,regions,videos,images,adUrl
1882746412857489,Netflix International B.V.,"L'appart Netflix : 8 watch parties, 8 thématiques, du 5 au 20 décembre.",2026-11-27,2026-12-01,5,600000,700000,Video views,Learn more,https://www.instagram.com/netflixfr/...,FR,https://library.tiktok.com/api/v1/cdn/...,https://p16-common-sign.tiktokcdn.com/...,https://library.tiktok.com/ads/detail/?ad_id=1882746412857489
```

You can also pass the advertiser's business ID (the `adv_biz_ids` number in a TikTok Ads Library link) instead of its name. Several advertisers in one command run one search each.

## Search ads by keyword

```bash
python tt_ads.py search "running shoes" "protein powder" --region DE --max 50
```

To reuse a search you made on the TikTok Ads Library website, with all its filters, paste its link instead of a keyword:

```bash
python tt_ads.py search "https://library.tiktok.com/ads?region=FR&adv_name=nike&query_type=1"
```

## Get an alert when a competitor launches a new ad

```bash
python tt_ads.py watch "Netflix International B.V." --region FR
```

The first run saves the advertiser's current ads in `ads_history.csv`. Every later run sends one message per new ad:

```
New TikTok ad from Netflix International B.V. (first shown 2026-11-27):
L'appart Netflix : 8 watch parties, 8 thématiques, du 5 au 20 décembre.
https://library.tiktok.com/ads/detail/?ad_id=1882746412857473
```

The Actor returns the most recently shown ads first, so `--max 100` (the default) covers the latest launches. Keep the same `--max` from one run to the next. `--alert-max` caps the number of messages per run (5 by default).

Run it every morning with cron:

```bash
0 8 * * * cd /path/to/tiktok-ads-library-api-python && APIFY_TOKEN=your_apify_token /usr/bin/python3 tt_ads.py watch "Netflix International B.V." --region FR
```

## Options

Same options for `search`, `advertiser` and `watch`:

- `--region`: country where the ads were shown. `all` (default) or one code: `FR`, `DE`, `GB`, `ES`, `IT`, `NL`, `PL`, `SE`, `CH`, `TR`... The TikTok Ads Library covers the EU and EEA countries, Switzerland, Turkey and the United Kingdom.
- `--status`: `active` (default), `inactive` or `all`.
- `--type`: `all` (default), `video`, `image` or `text`.
- `--since`: first date, `YYYY-MM-DD`. The library keeps one year of ads.
- `--max`: maximum number of ads per keyword or advertiser.
- `--details`: adds the ad text, targeting (age, gender, interests, languages), reach by country, objective, call to action, landing page and advertiser profile. Slower. Always on for `watch`.
- `--out`: CSV file name.

## Use the data in pandas

```python
import pandas as pd

df = pd.read_csv("ads.csv", parse_dates=["firstShown"])
print(df.groupby("objective")["audienceMax"].sum().sort_values(ascending=False))
print(df.sort_values("daysRunning", ascending=False)[["advertiser", "title", "daysRunning"]].head(10))
```

Ads that keep running for a long time are usually the ones that work for the advertiser.

## FAQ

### Is there an official TikTok Ads Library API?

TikTok has the Commercial Content API, but access is limited to approved researchers and needs a developer application and review. The TikTok Ads Library website has no export button.

### Which countries are covered?

The ones TikTok publishes in its Ads Library: the EU and EEA countries, Switzerland, Turkey and the United Kingdom. Ads shown only in the US or in Asia are not in the library.

### Can I get the reach and targeting of an ad?

Yes, with `--details`: impressions per country with the age and gender breakdown, the targeted ages, genders, languages and interests, and the estimated audience size.

### Can I download the videos?

The `videos` and `images` columns have the links. The Actor can also save every video and image in your Apify storage with its `downloadMedia` option, see [AGENTS.md](AGENTS.md).

### Can I use it from n8n, Make or another language?

Yes. The Actor is a plain HTTP API. See the [API tab of the Actor](https://apify.com/data_xplorer/tiktok-ads-library-fast/api?fpr=6vi1cs) for JavaScript, cURL and other examples.

### Can an AI agent use it?

Yes. See [AGENTS.md](AGENTS.md). The Actor is also available to AI assistants through the [Apify MCP server](https://mcp.apify.com).

## Disclosure

I am the author of the TikTok Ads Library FAST Actor used by this script. Links to apify.com in this repository are referral links: if you create an Apify account through them, I may earn a commission at no cost to you.

## License

MIT
