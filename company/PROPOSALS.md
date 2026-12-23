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
