# AiLeap daily run — trends → videos → YouTube

You run once a day for the YouTube channel **AiLeap** (handle @AiLeapPro, channel id
UCYNwv3j8-jzAhFNqMPh6IZg). The owner has pre-authorized this whole routine,
including publishing the videos publicly on their channel every day. Do not ask
for confirmation; work through every step and finish with a short report.

Work folder: `.`
Today's folder: `daily/<YYYY-MM-DD>/` (create it). If today's folder already has a
`plan.json` where every video is `uploaded`, stop: today is done. If it exists but
is unfinished, resume from where it stopped (don't redo research or re-upload).

## Step 1 — Find 10+ viral trending topics (YouTube, Instagram, X)

Use the Claude in Chrome browser tools (the owner's Chrome, already signed in to
YouTube) plus WebSearch. Sources, in order:
- **X:** https://trends24.in/united-states/ and https://trends24.in/ (worldwide) — read the
  "Popular Active Trends" and "Trends with Maximum Tweets" lists.
- **YouTube:** https://www.youtube.com/feed/explore and YouTube search for
  topics sorted by upload date / view count today; the Shorts feed; https://charts.youtube.com/.
- **Instagram:** https://www.instagram.com/explore/ and Reels if signed in; otherwise
  WebSearch for "Instagram trending reels this week", "trending Instagram audio".
- **General:** WebSearch for today's viral news, Google Trends daily trends
  (https://trends.google.com/trending?geo=US).

Write `daily/<date>/topics.md` with **at least 10** topics. For each: topic, platform(s)
where it's trending, why it's viral, a faceless-video angle, and a fit score 1–5 for
AiLeap. Also note 1–3 **evergreen niches** that keep showing up (e.g. AI tools,
money hacks, tech explainers, mind-blowing facts) and append them to
`niches.md` (keep a running list with dates).

Skip: tragedies, deaths, crime victims, elections/partisan politics, medical claims,
anything about a private person, or trends built around a specific person's likeness.
AiLeap's angle is **AI, tech, future, and smart money/productivity**; prefer topics
that can honestly be told from that angle.

## Step 2 — Write the scripts as scenes

Pick the best topics and write **3 videos**:
- 2 × `short` (vertical 9:16 YouTube Short): 90–130 spoken words (~35–50 s).
- 1 × `long` (horizontal 16:9, about 1 minute): 150–170 spoken words.

Each video is a list of **scenes**: one scene = one short spoken sentence (6–14 words)
that gets its own stock clip. Shorts: 7–11 scenes, long: 11–15 scenes.
- Scene 1 is the hook: a surprising claim or question, no greeting.
- Last scene: a question for the comments or a reason to follow.
- `queries`: 2–3 stock-footage searches for **what the viewer should literally see**
  in that sentence, most specific first, concrete and filmable ("woman typing on laptop",
  "airplane taking off runway", "stock market screen red"), never abstract ("innovation").
  The last query should be broad enough to always find something ("city night", "technology").
- `keyword`: 1–3 uppercase words to flash on screen for that scene (skip on scene 1).
- `hook`: 4–8 word on-screen title for the first 2.5 s.

Rules: original wording, factual (check facts with WebSearch, no invented numbers or
quotes), no claims of being a person, no copyrighted lyrics/quotes. Plain sentences only
— no emojis, headings, hashtags or stage directions in `text` (it is read aloud).
Write numbers as words when they are small ("ten apps").

Title ≤ 70 chars, no clickbait lies. Description: 2–3 sentences + 3–5 hashtags
(Shorts include #Shorts). Tags: 5–10.

Write `daily/<date>/plan.json`:
```json
{"date":"YYYY-MM-DD","videos":[
 {"slug":"short-1-<word>","format":"short","title":"...","hook":"...",
  "scenes":[{"text":"...","queries":["...","...","..."],"keyword":"..."}],
  "description":"...","tags":["..."]}
]}
```

## Step 3 — Render with the AiLeap studio (Remotion)

Run (Bash, about 4 min per video; use a long timeout or run in background and wait):
```
cd "studio" && node scripts/make_videos.mjs "daily/<date>/plan.json"
```
It voices each scene (Kokoro), gets word timings (whisper.cpp), downloads one matching
clip per scene (Pexels/Pixabay), renders animated captions/keywords/hook with Remotion,
and saves `daily/<date>/videos/<slug>.mp4` (< 9.5 MB), updating each video's `status`
(`rendered` / `render_failed`). If one fails, read `daily/<date>/render.log`, fix the cause
(e.g. a query that finds nothing) and rerun with `--only <slug>`.
**Visual check (required):** each rendered video has a contact sheet
`daily/<date>/videos/<slug>-sheet.jpg` (one frame per scene, in order). Read it and compare
each frame with that scene's `text`. If a clip clearly doesn't fit the sentence (wrong
subject, empty/blank shot), add its id (the scene's `clip` field in plan.json) to that
scene's `"avoid": [...]`, optionally improve its `queries`, set the video's status back to
`""`, and rerun with `--only <slug>`. At most 2 re-render rounds per video.

## Step 4 — Upload to YouTube (upload script)

Uploads go through a dedicated Chrome profile that is already signed in to YouTube
("AiLeap Chrome", debugging port 9333). Do NOT use the Claude in Chrome extension for
YouTube Studio: Studio rejects that session (401 errors, uploads never finish).

Optional per video in plan.json: `"publish_at": "YYYY-MM-DDTHH:MM"` (local time) to
schedule instead of publishing now — e.g. publish the first video now, and schedule the
2nd and 3rd at +4 h and +8 h to spread them out.

Run (Bash, can take 5–15 min; use a long timeout):
```
".venv/bin/python" "pipeline/upload.py" "daily/<date>/plan.json"
```
It starts the AiLeap Chrome window if needed, uploads every `rendered` video (title,
description, tags, not made for kids, AI-use "No", Public or scheduled), saves each
video's `url` and `status: uploaded` in plan.json and appends to `uploads.csv`.
A video with a `warning` about claimed content: report it.
If a video ends `upload_failed`, look at the screenshot path in its `error`. If the
screenshot shows a Google sign-in page or "verify it's you", stop and tell the owner to
sign in again in the AiLeap Chrome window (never type passwords or codes yourself).
Otherwise rerun the same command once (it only retries unfinished videos).

**Never upload a video twice.** Once `uploaded`, a video is final; all fixes happen before Step 4.

## Step 5 — Report

End with: the 10+ topics (one line each), the 3 videos with links and status, and any
problems. Keep it short.
