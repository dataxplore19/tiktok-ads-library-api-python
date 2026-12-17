# Changelog

Updates to the [TikTok Ads Library FAST](https://apify.com/data_xplorer/tiktok-ads-library-fast?fpr=6vi1cs) Actor used by this repository. Click **Watch > Custom > Releases** at the top of the page to be notified of new ones.

## Actor v5.9 (2026-12-17)

- Ad details are complete again on larger runs (since 2026-12-16, some ads came back without their details).
- Faster runs with ad details.

## Actor v5.8 (2026-12-17)

- Faster start when TikTok shows a verification during the search.
- Fewer wasted retries when TikTok refuses a page of results.
- Runs without ad details or media use less memory.
- A search with no ads now returns one row saying so.

## Actor v5.7 (2026-12-16)

- Usage limits for accounts on the free Apify plan. Paid plans are not affected.

## Actor v5.6 (2026-12-07)

- Clearer log when a run slows down: if no new ad is saved for 30 seconds, the log says what the scraper is waiting for.

## Actor v5.5 (2026-12-04)

- Fixed a problem where some runs returned no ads.
- Searches start a few seconds faster.

## Actor v5.4 (2026-12-02)

- Lighter runs: the Actor downloads less data from TikTok for each search. Results are the same.

## Actor v5.3 (2026-12-02)

- Fixed a problem where some runs returned no ads or fewer than expected.

## Actor v5.2 (2026-11-25)

- Clearer outcome when TikTok cannot be reached: a temporary connection problem ends the run with a clear message instead of a technical error.
- Lighter and faster start, and a search that gets no answer is stopped after a short delay.

## Actor v5.1 (2026-11-24)

- Fewer empty runs when the site is slow to load, faster recovery when a search is briefly blocked, and no more stuck runs.

## Actor v5.0 (2026-11-24)

- Keeps returning ads after TikTok added extra protection to its Ads Library.

## Actor v4.9 (2026-11-19)

- Much more reliable long searches: the run keeps collecting past the usual limit instead of stopping early.

## Actor v4.6 (2026-11-08)

- Many more ads on big searches: when TikTok cuts a search short, it is split automatically into smaller searches.

## Actor v4.4 (2026-11-06)

- Fixed lists stopping at 12 or 24 ads after TikTok changed how its Ads Library pages through results.
