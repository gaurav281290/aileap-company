# Proposals for the owner

Readable copy of company/decisions.json (the record). Editing this file changes nothing.
The owner answers on Telegram: `approve N` / `reject N`.

## P1 — Clear YouTube 'Verify it's you' block on uploads (open)

- Raised: 2026-12-20
- Why: Published records for 2026-12-18 micron/inkling carry error 'blocked by Verify it's you before upload' yet have youtube_url; videos may not be live. Platform block = Level 3.
- Change: Owner completes YouTube verification on the publisher machine account, confirms the two 2026-12-18 URLs are live, and says whether to re-upload.

## P2 — Allow weekly review to write company/ files (open)

- Raised: 2026-12-20
- Why: The 2026-12-20 Sunday review could not save metrics, audience research, playbooks, LOG rows or the weekly report: Write/Edit on company/metrics, company/research, company/playbooks and company/reports were denied for the Manager, Growth and Research. Analysis exists only in the run transcript.
- Change: Grant Write/Edit permission on company/metrics/, company/research/, company/playbooks/, company/reports/ and company/LOG.md in the Sunday weekly-review workflow, then re-run the review.

## P3 — Allow one extra single-scene re-render round for a held video (open)

- Raised: 2026-12-23
- Why: The Short was held in 4 production runs in a row (12-22 19, 12-23 02, 07, 13), each on one weak frame after the 2-round limit in the charter quality gate.
- Change: In company/CHARTER.md, Producer gate: change 'at most 2 re-render rounds' to 'at most 2 re-render rounds, plus 1 more when a video has exactly one weak frame, re-picking only that scene with all other clips pinned'.

## P4 — Let the publisher session upload MP4s to X (open)

- Raised: 2026-12-23
- Why: The X cross-post of the 2026-12-23 07 long failed at 15:05: 'Chrome file_upload not permitted for this MP4 (session read permission / auto-mode block); nothing posted' (company/published/2026-12-23-07-long-07-timesaved.x.json).
- Change: Owner checks the publisher machine and, if they agree, allows its session to read and upload rendered MP4s for X posts. Publisher confirms nothing went out on @AiLeapPro before any retry.

## P5 — Check the publisher: X posting stopped and three long videos are stuck as drafts (open)

- Raised: 2026-12-27
- Why: Newest X record is 2026-12-25 00:49. On 12-27, 13 videos and 1 native post had no X record; 6 expire after Dec 27, 3 after Dec 28, 5 after Dec 29. 12-23 02, 12-23 23 and 12-27 07 longs stayed YouTube drafts. The cause is not known from the repo (may relate to P1 or P4).
- Change: Owner checks the publisher machine: why X posting stopped, and restarts it if appropriate (check @AiLeapPro first so nothing posts twice); publishes or discards the three drafts; confirms whether the two 12-21 13 videos with error notes are on YouTube.

## P6 — Have the publisher record views and followers (open)

- Raised: 2026-12-27
- Why: No published record holds any views, likes or follower numbers, so the Sunday review cannot rank videos, double down or test formats. The 12-18 Level 2 decision to record metrics has produced no data.
- Change: Allow the publisher session on the publisher machine to read YouTube Studio analytics for the AiLeap channel and X post metrics for @AiLeapPro (read only), and save them with date in company/published/*.json once a day.

## P7 — Sign YouTube back in on the publisher machine (open)

- Raised: 2027-01-01
- Why: Publishing is blocked: company/published/_status.youtube.json shows NOT_SIGNED_IN since 2026-12-31 15:18 (+07). long-14-usbc is waiting and the two 23:00 videos cannot upload until this is cleared; all three reach their last eligible day on Jan 2.
- Change: Owner signs in to the AiLeap YouTube account on the publisher machine, completing any check YouTube asks for, then replies 'resume youtube' on Telegram. No agent types a password or code.
