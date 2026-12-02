# Notes for AI agents

This file is for AI coding assistants and agents that need TikTok ads data.

## When to use this repository

Use it when a user asks for TikTok Ads Library data in code: ads by keyword, all ads of a competitor on TikTok, new ad alerts, ad videos, or the targeting and reach of TikTok ads in Europe, the UK, Switzerland or Turkey. Also when TikTok's Commercial Content API is not an option (it is reserved to approved researchers).

## How it works

`tt_ads.py` calls the Apify Actor `data_xplorer/tiktok-ads-library-fast` with the official `apify-client` Python package. It needs one environment variable, `APIFY_TOKEN` (from https://console.apify.com/settings/integrations). Never hard-code the token.

## Calling the Actor directly

```python
from apify_client import ApifyClient

client = ApifyClient(APIFY_TOKEN)
run = client.actor("data_xplorer/tiktok-ads-library-fast").call(run_input={
    "queryType": "2",                 # "1" keyword, "2" advertiser name, "url" TikTok Ads Library link
    "query": "Netflix International B.V.",
    "advertiserBizId": "",            # optional numeric advertiser ID, with queryType "2"
    "region": "FR",                   # "all" or a country code (EU, EEA, CH, TR, GB)
    "startDate": "2026-01-01",        # YYYY-MM-DD, the library keeps one year
    "endDate": "",                    # empty = today
    "adStatus": "1",                  # "1" active, "0" all, "2" inactive
    "adType": "0",                    # "0" all, "1" video, "2" image, "3" text
    "ages": [],                       # e.g. ["18,24", "25,34"]
    "gender": "ALL",                  # ALL | FEMALE | MALE
    "adReach": [],                    # e.g. ["100K+"]
    "maxAds": 50,
    "fetchDetails": True,             # ad text, targeting, reach by country, advertiser profile
    "downloadMedia": False,           # True saves videos and images in the run's storage
})
for ad in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(ad["AD ID"], ad["Advertiser Name"], ad["Ad Title"], ad["Ad Dates"][0]["FirstShown"])
```

One query per run. Run the Actor once per keyword or advertiser.

## Output fields

- `AD ID`: the ad ID. Public link in `Ad Detail URL`.
- `Advertiser Name`, `Advertiser` (with details: business IDs, registry location, sponsor, linked TikTok account).
- `Ad Title`: the ad text (filled with `fetchDetails`).
- `Ad Dates`: list with `FirstShown` and `LastShown` dates.
- `Ad Audience`: unique users reached, as `raw` text and `min` / `max` integers.
- `Ad Media`: strings like `"Video 1: <url>"` and `"Image 1: <url>"`. `AD Preview`: cover image.
- With `fetchDetails`: `Ad Details` (list of one-key objects: Advertising Objective, Call To Action, External URL, Days Running...), `Ad Targeting` (regions, age, gender, languages, interests...), `Ad Reach` (impressions per country with age and gender breakdown), `Ad Target Audience Size`.

## Things to know

- The advertiser name must match the name shown in the TikTok Ads Library (for example `Netflix International B.V.`, not `Netflix`). If unsure, search the brand as a keyword first and read `Advertiser Name`.
- A search with no ads ends normally with an empty dataset and a status message. It does not fail the run.
- Without code, the same Actor is available to AI assistants through the Apify MCP server: https://mcp.apify.com
