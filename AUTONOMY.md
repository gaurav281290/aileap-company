# AiLeap on autopilot (no AI agent)

The **autopilot** makes AiLeap's videos with ordinary code, on a timetable, without calling any AI
agent. Rendering, voice, captions, stock clips, release and the publisher machine already were plain
code. The autopilot replaces the AI "Manager" and its employees (Research, Writer, Producer, Growth).

## What runs, and when

| When (Bangkok time) | Where | What |
|---|---|---|
| **Every 2 hours** (07:00, 09:00 … 05:00 Bangkok time) | GitHub Actions, workflow `autopilot` | Takes the next Short from the script queue, renders it, checks it, then attaches and releases (or holds) it, commits the records and sends a Telegram report. **Shorts only** since 2027-01-02, so 12 a day |
| The **first run of each day** | GitHub Actions, workflow `autopilot` | **Fresh topic ideas**: reads 12 tech and money news feeds, picks the freshest on-topic headlines and saves them to `company/ideas/<date>.md`. The top 6 go to Telegram |
| Always on | Publisher machine, service `aileap-shorts-bot` (`autopilot/bot/`) | **Telegram bot**: at 06:30 writes up to 12 Short scripts from the day's top stories with Claude and queues them (each with a Remove button). See *Trending Shorts* below |
| Every 10 minutes | Publisher machine (unchanged, `publisher/`) | Uploads to YouTube/X **only** videos that were released |

GitHub sometimes starts timetabled jobs late, by up to an hour or two; a late run just queues behind the one before it.
To make long videos again, set `AUTOPILOT_FORMATS: short,long` in the workflow's `env`.

The old AI workflows (`production`, `scouts`, `weekly`) are still there but no longer on a timetable
after the switch-over. They only run if someone starts them by hand.

### One run, step by step (`autopilot/run.py`)
1. **Pick scripts.** The next unused file, in alphabetical order, from `autopilot/queue/short/` and
   from `autopilot/queue/long/`. A script counts as used once a `daily/<date>/<hour>/plan.json`
   names it (`"queue_id"`), so each script is used once only.
2. **Render.** This is the existing `studio/scripts/make_videos.mjs`: Kokoro voice, whisper timings,
   Pexels/Pixabay/Coverr clips and Remotion. To keep the videos from looking alike, it prefers stock clips
   not used in the last 7 days: a recent clip is reused only for a scene where no fresh clip matches
   well, so scenes don't fall back to random city shots. The day's second video never reuses the
   first one's clips.
   It also skips two more kinds of clip:
   - **Unsuitable tags.** Before rendering, `autopilot/clipfilter.py` runs the same stock searches and
     drops any clip tagged green screen or chroma key, mockup, covid, coronavirus, pandemic,
     quarantine, face mask, blurred, blurry or out of focus.
   - **Your never-use list.** Any clip in `autopilot/blocked_clips.json`.

   All of these go into an `"avoid"` list on the first scene in `plan.json`. The videos render one at a time.
3. **Check by rules, not by eye.** A video passes when it rendered, is 0.5–9.5 MB, is the right
   length (Short 15–59 s, long 30–600 s), has sound and picture, and found a stock clip for every
   scene. A video that fails is **held** (never published). The other video still goes out.
4. **Record.** It adds rows to `company/LOG.md`, writes the report `company/reports/<date>-<hour>.md`,
   and prints how many runs the queue has left.
5. **Finish.** This is the existing `scripts/ci_finish.sh` and `finish_run.py`: it releases or holds
   the videos, commits, and sends the report to Telegram.

## Nothing is published until you say so
The workflow runs in **hold mode** by default, so videos are made and saved but the publisher skips
them. To go live, open GitHub, then the repository, then **Settings → Secrets and variables → Actions →
Variables**, and add `AUTOPILOT_LIVE` = `true`. To go back to hold mode, delete it or set it to `false`.

## What you lose compared with the AI version
- **No fresh news.** The scripts are timeless tips (phone safety, scams, money basics, AI explained).
  Topical videos need a person or an AI to write them.
- **No eye check.** Nothing looks at whether each clip matches the words. The rules catch broken,
  silent, oversized or clip-less videos, but not a clip that is just a poor match.
- **No native X posts** and no growth notes. The publisher still posts the long videos to X, as before.

## The script queue: the one thing that needs topping up
The queue holds the Short scripts in `autopilot/queue/short/`. At 12 a day, **it empties fast: 12 scripts
last one day.** The Telegram report warns when fewer than 12 are left. When the queue is empty, runs
make nothing and send a "queue empty" message. Long-video scripts in `autopilot/queue/long/` are no
longer used.

To add a script, copy any file in `autopilot/queue/short/` or `/long/`, give it the next number
(for example `015-my-topic.json`), change the words, commit and push. Each scene has the spoken
`text`, an on-screen `keyword` (1–3 words) and footage `queries` (simple stock-video searches,
most specific first). Use a different, concrete picture for each scene (who, doing what, where), not
the same phone or laptop shot every time. A Short needs 5–12 scenes; a long video needs 7–20. Broken files are skipped
and named in the run log. To check the queue:

```bash
python3 autopilot/run.py --status
```

## Fresh topic ideas (fetched daily, written by a person)
`autopilot/topics.py` reads the news feeds in `autopilot/feeds.json` (TechCrunch, The Verge, Ars Technica,
9to5Google, 9to5Mac, MacRumors, Engadget, BleepingComputer, Krebs on Security, Hacker News and two CNBC
feeds). It keeps stories from the last 36 hours that are about AI, phones, scams and security, or money,
and drops politics, deals and stock-market news. Stories that several sources cover rank higher. It never
lists the same link twice, and a broken feed is skipped without stopping the run.

It **only suggests**: code can't check facts or write a good script. To use an idea, open the link,
confirm the facts, and write a queue script, the same way as above. Put a newer number at the front of
the queue to make it go out sooner, for example `000-topic.json` comes before `001-...`. To change the
sources or subjects, edit `autopilot/feeds.json`. To try it without sending anything:

```bash
python3 autopilot/topics.py 2026-12-25 --no-send
```

## End card
Every video ends with a 3-second AiLeap card: "One Minute One News", then Like, Share and Subscribe
buttons, with the Subscribe button animated as if clicked. It is drawn in `studio/src/Video.tsx`
(`EndCard`).

## Animated scenes (motion graphics)
A scene can use an animation drawn by code instead of a stock clip. Add a `"visual"` to it; the
spoken `text` and captions stay the same. Don't use one on scene 1, because the opening title
covers it. The templates are:

| type | example |
|---|---|
| `number` | `{"type": "number", "value": 72, "prefix": "$", "suffix": "%", "label": "The rule of 72"}`: the number counts up |
| `steps` | `{"type": "steps", "title": "iPhone", "items": ["Settings", "General", "Software Update"]}`: 2-5 steps, one lit at a time |
| `checklist` | `{"type": "checklist", "title": "3 steps", "items": ["Password manager", "Two-step login"]}`: 2-5 ticks |
| `growth` | `{"type": "growth", "start": 100, "rate": 6, "years": 12, "label": "$100 at 6% a year"}`: a compound-growth curve |
| `bars` | `{"type": "bars", "title": "50 / 30 / 20", "items": [{"label": "Needs", "value": 50}, ...], "suffix": "%"}`: 2-5 bars |
| `compare` | `{"type": "compare", "left": {"title": "Avalanche", "text": "..."}, "right": {"title": "Snowball"}, "good": "right"}`: side by side, with an optional tick and cross |
| `icon` | `{"type": "icon", "name": "lock", "text": "Look for https", "tone": "good"}`: icons are lock, shield, phone, warning, money, chat, bell, check, cross, clock, wifi, card, spark, cloud, user, qr, key, eye, home; tone is good, bad or neutral |

Broken visuals are caught when the queue is read, and that script is skipped. The designs live in
`studio/src/Visuals.tsx`. They were installed, with the end card, by
`bash autopilot/install_studio_update.sh` from the copies in `autopilot/studio_patch/`.

## Blocking a bad clip
If a video shows a clip you don't like, open that run's `daily/<date>/<hour>/plan.json` and find the
scene's `"clip"` (for example `pixabay-88686`). Add it to `autopilot/blocked_clips.json` with a short
reason, then commit and push. It will never be used again. To block a whole kind of footage, add a
word to `BAD_TAGS` in `autopilot/clipfilter.py`. The rules still can't see a clip that is just a poor
match, so it's worth looking at the contact sheets (`videos/*-sheet.jpg`) before you switch publishing on.

## Trending Shorts (Telegram bot + AI writer)
This is the one part that uses an AI model, with one Claude API call per script. **There's no approval
step** (the owner chose this on 2027-01-02): scripts go out unless you remove them.

1. **06:30 every morning**, the bot takes the day's top fresh stories and, by itself, writes up to
   **12 Short scripts** (`AILEAP_BOT_AUTO_PER_DAY` in the service settings). For each one it fetches the
   article and asks Claude (`claude-opus-5-6`) for a Short in the queue format, using only facts from the
   article, with animations where they fit. The source line is added by code. The autopilot's checks
   run on the result, with one retry.
2. **Each script that passes** goes straight to `autopilot/queue/short/000-news-…json`. News scripts go
   first, so they go out one every 2 hours. You get a message for each, with every published line, the
   source link and a **❌ Remove** button. Tap it before the Short is made to take it out.
3. `/ideas` lists fresh stories with number buttons. Tapping one writes and queues that story the same way.

Safeguards, since nobody reviews the scripts first:
- **Trusted news sites only:** TechCrunch, The Verge, Ars Technica, 9to5Google, 9to5Mac, MacRumors,
  Engadget, BleepingComputer, Krebs on Security and CNBC, checked on the final address after redirects
  (`TRUSTED` in `autopilot/bot/writer.py`). Other links, such as Hacker News stories, are skipped.
- **No links, phone numbers or @handles** anywhere in a script. The source line is added by code.
- **A one-hour hold:** a news script can't be used by a run until an hour after it's queued
  (`"not_before"`), so Remove always has time to work. Remove refuses once a run has made the Short.

Other messages: `/queue` says how many Shorts are waiting, and `resume youtube` / `resume x` lifts a pause.
The bot is the only reader of the bot's Telegram messages, so the GitHub runs don't read them.

- **Cost:** about $0.05–0.15 per script, billed to the Anthropic account that owns the key. You only pay for
  drafts you ask for.
- **Facts:** nobody checks the script before it goes out. The AI is told to use only the article, but it can
  still get a detail wrong. Skim the bot's messages and tap Remove if something is off.
- **Where it runs:** the publisher machine, service `aileap-shorts-bot`, code in its own clone
  `/opt/aileap-publisher/bot-repo`, state in `/opt/aileap-publisher/work/bot-state.json`, key in
  `/etc/aileap/bot.env` (readable by root only). Logs: `ssh root@<publisher> journalctl -u aileap-shorts-bot -n 50`.
- **Stop it:** `ssh root@<publisher> systemctl disable --now aileap-shorts-bot`. The autopilot keeps using the queue.
- **Install or update** (from this folder on your Mac):
  ```bash
  ssh root@<publisher> 'bash -s' < autopilot/bot/install_on_publisher.sh
  ```
- **Change the key:** run this in your own Terminal (it asks for the key without showing it):
  ```bash
  ssh -t root@<publisher> 'read -rsp "Anthropic API key: " k; echo; umask 077; printf "ANTHROPIC_API_KEY=%s\n" "$k" > /etc/aileap/bot.env; systemctl restart aileap-shorts-bot'
  ```

## How to check on it
- **Telegram**: the topic ideas each morning, then one message after every run (what passed or was held, and how many days the queue has left).
- **GitHub → Actions → autopilot**: a green tick means at least one video passed. A red cross means nothing passed or the queue is empty. Click the run for the log.
- **Files**: `daily/<date>/<hour>/plan.json` (each video's `checked` and `check_problems`), `company/reports/`, `company/LOG.md`.

## If YouTube or X signs the publisher out
Google and X sign the publisher machine out from time to time. When that happens, the publisher
pauses that platform. Nothing is lost: released videos wait, as long as they are under 4 days old.
The Telegram report shows the pause, and so does `company/published/_status.youtube.json` (or
`_status.x.json`). To fix it:
1. Sign in again, using the publisher's address:
   ```bash
   bash scripts/signin_session.sh root@<publisher address> youtube
   ```
   Then sign in to the AiLeap account in the Screen Sharing window and press Enter in the Terminal.
2. Send `resume youtube` (or `resume x`) to the AiLeap Telegram bot. The bot lifts the pause right away,
   and the publisher starts uploading again at its next 10-minute check.

## How to stop it
- **Pause everything**: GitHub → Actions → **autopilot** → "…" → **Disable workflow** (turn it back on the same way).
- **Stop publishing but keep making videos**: remove the `AUTOPILOT_LIVE` variable.
- **Run once now**: GitHub → Actions → autopilot → **Run workflow**.

## Switching over (one time, done by you)
This session wasn't allowed to change the workflow folder itself. The autopilot is on the
`autopilot` branch. To switch over, run these in the repo folder, one at a time:

```bash
git checkout main
```

```bash
git pull
```

```bash
git merge autopilot
```

```bash
bash autopilot/switch_over.sh
```

```bash
git push
```

The script adds `.github/workflows/autopilot.yml`, removes the timetable from the three AI
workflows and commits. Pushing is what makes GitHub use them. To try it straight away, go to GitHub →
Actions → autopilot → **Run workflow**. It runs in hold mode, so nothing is published.

(The shared setup step still installs Claude Code because `scripts/ci_setup.sh` does. The autopilot
never runs it.)

## Tests
```bash
python3 -m pytest autopilot -q
```
