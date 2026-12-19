# Producer playbook

Living notes. Add `- YYYY-MM-DD: lesson (evidence: result or link)`. Newest at the bottom.

## Lessons
- 2026-12-18: Abstract queries return off-topic clips (a soda can for "AI voice", a railing for "waiting", water for "speech index"): describe a person and an object you can film. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: Contact sheets catch most bad clips; a typical run needed 2-6 clip swaps. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: Queries for charts, leaderboards, servers and data centers often return dark or empty night shots; "walkie talkie" returned a restaurant. Prefer daylight people-at-laptop, cash, handshake and meeting-room queries; the fallback "city night" gives aerial night cities that fit nothing. Render takes about 5 min (short) and 8 min (long). (evidence: daily/2026-12-18/04 render.log and sheets; 7 swaps in round 1, 4 frames still weak)
- 2026-12-19: Specific product or animal names ("panda", "bunny", "Alilo") and "stock chart on phone" or "index buying" queries returned blurry macro shots, Christmas dioramas, blue LED stripes, purple tunnels, black frames and a pickup truck. Use generic "child with plush toy at home" or "person using laptop at home". A rerun with --only re-picks every scene that has no pinned "clip", so scenes that were fine can regress and an avoided clip can return in another scene: keep good scenes' "clip" ids and put every failed id in "avoid" on all scenes. A long render takes about 8 min. (evidence: daily/2026-12-19/20 render.log and sheets; short 4 of 10 frames still weak after round 1, long 3 of 13 still failing)
