# Research — 2026-12-20 06:00 (+07)

Access: trends24 and Google Trends not reachable this run (not tried via fetch beyond past 403 notes; no trend rank data). Used Robot Report, aiweekly.co/alerts, Interesting Engineering, WebSearch. Excluded (last 3 days): toys pulled, Anthropic $2T, ServiceNow, quantum-safe, CreateMe, Atlas, Ring drone, JPMorgan AI stocks, plus uploads.csv topics Dec 16-18.

## Pick 1 (Short): NVIDIA SuperSONIC, one AI brain makes a Unitree G1 humanoid climb stairs, open doors, pick things up
Angle: "Tesla FSD for humanoids" claim from the researcher; show the real-robot success rates and what still fails.
Facts (all from https://www.humanoidsdaily.com/news/nvidia-supersonic-unitree-g1-single-policy-loco-manipulation, opened Dec 20; article dated Dec 19, 2026; announced Dec 18, 2026 by NVIDIA GEAR researcher Zhengyi Luo):
1. One policy runs a Unitree G1 through navigation, stair and curb climbing, pick-and-place, and opening doors, drawers and cabinets, from short text prompts plus marked targets in the robot's camera view.
2. Stairs: 171 of 176 real-world flights; 99 of 100 on a four-step lab staircase.
3. Navigation: 178 of 184 runs in two unseen rooms.
4. Tabletop pickup: 94 of 100 objects (up to two retries per trial); floor pickup 78%.
5. Doors, cabinets, drawers: 78% over 105 trials.
6. Fall recovery: 40 of 40, versus 0 of 40 for the predecessor SONIC.
7. Hardware: 29-joint Unitree G1 EDU with an NVIDIA Jetson Thor in a backpack.
8. Luo called it "our answer to what FSD for humanoids could look like" (quote as reported by Humanoids Daily). He also said humanoids "still lag considerably behind the best robotic arms" on tabletop manipulation.
9. NVIDIA says it will open-source it; code "coming soon", no release date, weights unclear.
Also opened: https://nvlabs.github.io/GEAR-SONIC/ (SONIC predecessor: 1.2M to 42M parameters, 100M+ frames, 700 hours mocap, 21,000 GPU hours; Science Robotics 2026 vol 11 issue 117; no date and no SuperSONIC mention).
Unverified, do not use: any "SuperSONIC" detail beyond the Humanoids Daily article (single source; searches found no second source), the release date, any video footage claim (Humanoids Daily page shows only a cover image). Success rates are NVIDIA's own lab results, say so.

## Pick 2 (Long): Amazon's AI smart glasses for delivery drivers: 5,000 this year, 20,000+ by end of 2027
Angle: what the driver sees step by step (park, glasses wake, find package, pet icon, wrong-address warning, auto proof of delivery) and what Amazon says about privacy. Caveat: not brand-new news. Retail Dive covered the rollout Nov 9, 2026; an aiweekly item on Dec 18 pointing to WSJ could not be opened (WSJ blocked), so do not say "this week" or "for Christmas".
Facts:
1. Amazon plans to deploy 5,000 pairs this year and aims for more than 20,000 by the end of 2027. Source: https://www.aboutamazon.com/news/transportation/smart-glasses-amazon-delivery-drivers (Amazon, published Oct 22, 2025; page shows "updated Oct 23, 2026"); Retail Dive, Nov 9, 2026: https://retaildive.com/news/amazon-deploys-thousands-of-smart-glasses-to-delivery-drivers/873762
2. Hundreds of drivers at more than 300 delivery service partners have used them since 2025 (Amazon page; Retail Dive says "since last year"). Retail Dive: use is optional.
3. After the driver parks, the display shows navigation and delivery instructions (e.g. gate codes, preferred drop-off spots); it confirms packages in the van and captures proof of delivery automatically (Retail Dive, Nov 9, 2026).
4. A paw-print icon with audio alert warns of a pet; a warning appears if a package is left somewhere that does not match the address (Retail Dive; Amazon page).
5. Privacy per Amazon: still images only, no video or audio; faces and license plates blurred; images encrypted and deleted after a short retention period; a switch turns the camera off; nothing captured while driving between stops (Amazon page).
6. Battery and computing sit in a small controller on the delivery vest; battery swappable (Amazon page). Battery life figure not given.
Unverified, do not use: WSJ "over 5,000 deployed for the holiday peak" (aiweekly summary only, WSJ not opened), per-driver time savings, Reddit driver complaints (search snippet only).

## Other candidates (not chosen)
See topics.md 06:00 block.
