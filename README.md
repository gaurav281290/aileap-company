# AiLeap Company

The production system behind the AiLeap YouTube channel and its X profile: a Manager
agent that delegates to employee agents (Research, Writer, Producer, Publisher, Growth),
runs on GitHub Actions, renders videos with Remotion, and hands finished work to a
separate publisher machine.

- `company/` — the office: charter, log, proposals, playbooks, research, reports
- `.claude/agents/`, `.claude/prompts/` — employee and Manager instructions
- `studio/` — video maker (Kokoro voice, whisper.cpp timings, stock clips, Remotion)
- `pipeline/` — YouTube upload and X posting helpers
- `publisher/` — the publisher service
- `daily/<date>/<HH>/plan.json` — every video ever planned

No keys, tokens or logins live in this repository; they are GitHub secrets or local files.
