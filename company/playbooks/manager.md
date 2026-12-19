# Manager playbook

Living notes. Add `- YYYY-MM-DD: lesson (evidence: result or link)`. Newest at the bottom.

## Lessons
- 2026-12-18: Production runs on the Mac took about 25 minutes for 2 videos; the 4-hour cadence leaves room for one re-render round. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: X trend lists are mostly politics, sports and entertainment; AI news digests and company blogs give better topics. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: A cloud run with one re-render round took about 75 minutes (long render ~7 min per pass plus sheet checks); weak frames came from abstract queries and the "city night" fallback, so ask Writer for concrete daylight queries. (evidence: daily/2026-12-18/04/render.log, producer report)
- 2026-12-18: Generic screen queries ("laptop on desk showing website") return map screenshots; tell Writer to use people-doing-something queries. (evidence: daily/2026-12-18/13 producer sheet check, 5 weak frames)
- 2026-12-19: Run 20 ended with neither video passing the sheet check after 1 re-render round; a `--only` re-render re-picks every scene without a pinned "clip", so avoided clips came back and new weak frames appeared. Tell Producer to pin good clips and keep one global avoid list; tell Writer to avoid product/brand-specific stock queries (panda, bunny, "record close") and use generic people-doing-something queries. (evidence: daily/2026-12-19/20/render.log, producer report)
- 2026-12-19: Run 21 pinned good clips for the re-render, which kept them, but replacement picks for abstract/cable-like scenes ("limited exploitation", "equal urgency", "take inventory") still landed on blurry/abstract footage; security/compliance topics have little concrete footage, so prefer topics with physical subjects or give Writer one scene-per-sentence concrete object (evidence: daily/2026-12-19/21/render.log, producer report)
- 2026-12-20: Run 01 short (physical product, concrete queries) passed the sheet check after 1 re-render with pinned clips, but the long on factory/robot topic failed 5 of 13 frames on abstract-meaning sentences ("not connected to live production", "speed is about half"); give Writer a visible object per sentence even in explanatory scenes, and cap short at ~100 words since 110 words ran 54.9 s (evidence: daily/2026-12-20/01 producer report)
