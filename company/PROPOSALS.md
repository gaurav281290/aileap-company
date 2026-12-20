# Proposals for the owner

Readable copy of company/decisions.json (the record). Editing this file changes nothing.
The owner answers on Telegram: `approve N` / `reject N`.

## P1 — Clear YouTube 'Verify it's you' block on uploads (open)

- Raised: 2026-12-20
- Why: Published records for 2026-12-18 micron/inkling carry error 'blocked by Verify it's you before upload' yet have youtube_url; videos may not be live. Platform block = Level 3.
- Change: Owner completes YouTube verification on the publisher machine account, confirms the two 2026-12-18 URLs are live, and says whether to re-upload.
