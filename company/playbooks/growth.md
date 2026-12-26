# Growth playbook

Living notes. Add `- YYYY-MM-DD: lesson (evidence: result or link)`. Newest at the bottom.

## Lessons
- 2026-12-18: No numbers collected yet; the first Sunday review sets the baseline. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-22: Before calling a video published, read the `error` field in company/published/*.json; `state: done` can sit beside "not on YouTube" or "stayed a draft". (evidence: company/published/2026-12-21-13-long-13-padlaw.json, 2026-12-21-13-short-13-agents.json)
- 2026-12-22: Do not count on WebFetch of YouTube watch pages as a fallback for view counts from the run machine; numbers need to come from the publisher's records. (evidence: 2026-12-22 19 run, 3 of 3 watch pages redirected to google.com/sorry)
- 2026-12-23: A missing X record can mean late, not failed; check company/published/*.x.json again on the next run before calling it lost. (evidence: 12-22 19 long had no X record in company/reports/2026-12-23-13.md; its .x.json shows posted at 15:03 the same day)
- 2026-12-25: WebFetch cannot open x.com posts from the run machine, so a quote candidate's text and numbers cannot be verified this way; answer "none" unless another verified source gives them. (evidence: 12-25 04 run, HTTP 402 on 2 of 2 x.com status URLs)
- 2026-12-26: A missing X record has a deadline: the publisher only queues plans and X posts dated today or the 2 days before, so report the last day each can still go out. (evidence: publisher/records.py, WINDOW_DAYS = 3 in pending())
