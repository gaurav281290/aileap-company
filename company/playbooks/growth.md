# Growth playbook

Living notes. Add `- YYYY-MM-DD: lesson (evidence: result or link)`. Newest at the bottom.

## Lessons
- 2026-12-18: No numbers collected yet; the first Sunday review sets the baseline. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-22: Before calling a video published, read the `error` field in company/published/*.json; `state: done` can sit beside "not on YouTube" or "stayed a draft". (evidence: company/published/2026-12-21-13-long-13-padlaw.json, 2026-12-21-13-short-13-agents.json)
- 2026-12-22: Do not count on WebFetch of YouTube watch pages as a fallback for view counts from the run machine; numbers need to come from the publisher's records. (evidence: 2026-12-22 19 run, 3 of 3 watch pages redirected to google.com/sorry)
- 2026-12-23: A missing X record can mean late, not failed; check company/published/*.x.json again on the next run before calling it lost. (evidence: 12-22 19 long had no X record in company/reports/2026-12-23-13.md; its .x.json shows posted at 15:03 the same day)
- 2026-12-25: WebFetch cannot open x.com posts from the run machine, so a quote candidate's text and numbers cannot be verified this way; answer "none" unless another verified source gives them. (evidence: 12-25 04 run, HTTP 402 on 2 of 2 x.com status URLs)
- 2026-12-26: A missing X record has a deadline: the publisher only queues plans and X posts dated today or the 2 days before, so report the last day each can still go out. (evidence: publisher/records.py, WINDOW_DAYS = 3 in pending())
- 2026-12-27: Check that published records hold performance fields before planning any winner or double-down work; without them, report delivery outcomes only, labelled as such, and rank no hook, topic or format. (evidence: company/metrics/2026-W52.md, no views, likes, replies or follower data found in company/published/)
- 2026-12-27: Do not count publications from uploads.csv alone; it can include videos whose record carries an error note, so check it against company/published/*.json. (evidence: company/metrics/2026-W52.md, uploads.csv has 22 rows for Dec 21-27, 2 of them with error notes; 20 records are done with no error)
- 2026-12-27: Open the source page before recording a platform change; a search summary can give the wrong date. (evidence: search summary dated the YouTube Studio "Insights" rename December 14, 2026, while the page at https://socialbee.com/?p=66482, as read by WebFetch, dates it July 2026)
- 2026-12-27: Weekly field check found no change to X or YouTube features, analytics or Shorts that could be dated to Dec 21-27; month-only December items were not counted as this week's. (evidence: one web search plus a read of https://socialbee.com/?p=66482 on 2026-12-27)
- 2026-12-28: Re-read the X records before repeating an open proposal or an earlier count of missing posts; the picture can change within hours. (evidence: P5 and company/metrics/2026-W52.md listed 6 items expiring Dec 27 with no X record; all 6 now have done records, e.g. company/published/2026-12-26-13-short-13-airdrop.x.json finished 2026-12-27T21:32)
- 2027-01-01: Read company/published/_status.youtube.json at every run check; a sign-in block can start mid-day after earlier uploads succeeded, leaving released videos waiting against their 3-day window. (evidence: short-14-rss done 2026-12-31T15:17, then long-14-usbc waiting with NOT_SIGNED_IN at 15:18)
