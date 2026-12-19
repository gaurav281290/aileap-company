# Research — 2026-12-19 hour 06 (+07)

Access: trends24 403; Google Trends not tried (does not render). Used aiweekly.co/alerts (Dec 17-18 list), then opened each primary/secondary source below. Excluded: everything on the Manager list plus uploads.csv through Dec 18, daily/2026-12-18/*/research.md, daily/2026-12-19/03 (Helium, Rattle). Also skipped GPT-Live-1.2 (too close to Inkling/Duplex), Nvidia neocloud, OpenAI device, Micron plant, politics/lawsuit-about-suicide items. Siri 320->20 cap figure: no source opened, not used.

## LONG (~60 s): ClickHouse raises $500M at $25B, up from $15B in January (fit 4)
Angle: Goldman Sachs leads a $500M round into a database company most people never heard of. Why AI needs fast data systems, and how fast the price tag rose: $15B to $25B in under a year (money + AI infrastructure; fits the Broadcom/Cloudflare/Micron "where AI money lands" line, but a new company and layer: data, not chips).
Sources (opened this run): https://pulse2.com/clickhouse-raises-500-million-in-series-e-funding-led-by-goldman-sachs-at-25-billion-valuation/ (company press release as reported, Dec 14, 2026). Search results from thenextweb.com, techzine.eu, storagenewsletter.com (Dec 16) are consistent but I did not open them; I saw only the search summary.
Facts (all from pulse2 unless marked):
1. Announced Dec 14, 2026: $500 million Series E at a $25 billion valuation.
2. Prior valuation $15 billion at Series D in January 2026 (pulse2; the search summary calls it a 67% jump, which matches $25B/$15B).
3. Led by Growth Equity at Goldman Sachs Alternatives; new investors Qube Research & Technologies and Archerman Capital; returning investors include Bessemer, Coatue, Index Ventures, Lightspeed, Benchmark, T. Rowe Price.
4. San Francisco-based; real-time analytics database for AI apps; says it serves more than 5,000 customers including Tesla, Meta, Visa, Cisco (company's own list).
5. Customer results are company claims: Cisco cut infrastructure cost for a security workload by 75%; Visa cut reporting from multiple days to near-instant using AI agents.
6. Nikesh Arora, chairman and CEO of Palo Alto Networks, joined the board.
7. Money goes to R&D, international enterprise expansion, commercial operations.
8. Quote usable with attribution: Goldman's Mike Reilly: "AI is only as good as the data underneath it." CEO Aaron Katz: stitching together a dozen disconnected data systems "won't cut it".
9. Goldman Sachs Alternatives manages more than $706 billion in alternative assets (pulse2).
Uncertain - do not use: revenue, ARR, profit (none found); Bloomberg's earlier "in talks" report (not opened); whether the round has fully closed beyond the company's announcement; any "AI demand drives it" claim beyond the company's own wording.
Daylight visuals: a data-centre technician walking an aisle in bright light; a card payment at a shop counter (Visa angle); a trader/analyst at a window desk; a driver in a Tesla; a small team at a sunny whiteboard; a city skyline with a bank tower.

## SHORT (35-50 s): AI agents built working exploits for 45% of tested devices' firmware, a security company says (fit 3)
Angle: A security firm says AI agents reverse-engineered public firmware from home and office gear (cameras, routers, industrial controllers) and wrote working attacks for 45% of the devices it assessed. Honest framing: vendor study, not independent, and the number of devices is not disclosed. Takeaway for normal people: update your router and camera firmware.
Source (opened this run): https://techstartups.com/2026/12/17/ais-overlooked-security-threat-exploitable-software-in-devices-we-depend-on/ (Dec 17, 2026; CyberNewswire press release about Finite State's "BEACON Project", Columbus, Ohio).
Facts:
1. Announced Dec 17, 2026 by Finite State (CEO Matt Wyckhouse); data current as of Dec 16.
2. Analysed more than 170,000 public firmware and software images with over a million components, from 3,000+ companies.
3. In 45% of devices assessed, AI agents proved a full remote takeover with a working exploit; 63% had an identified path to remote takeover (company figures).
4. Method: AI agents reverse engineer firmware, find flaws, write and run exploits; other AI agents try to disprove each finding; humans review each disclosure; findings go privately to manufacturers.
5. 72% of findings had no prior CVE or public disclosure.
6. Device categories named: networking, security and surveillance (e.g. doorbell cameras), industrial automation, enterprise infrastructure, embedded computing.
7. Service is free to manufacturers; first full report planned Q1 2027.
Uncertain - do not use: how many devices were assessed (not disclosed); any named product or brand (none named); "medical devices/connected vehicles" (mentioned only as broader-risk examples); the 71%/50%/38% known-vulnerability stats (matches of component versions, release says matching does not prove exploitability). Say "the company says", the release is promotional.
Daylight visuals: a person plugging in or checking a home router near a window; a doorbell camera on a front door in daylight; a technician at a factory control cabinet; a laptop on a sunny cafe table; a hand tapping "update" on a phone.

## Backup SHORT: Public AI benchmark scores may be unreliable (fit 3)
Source (opened): https://hamel.dev/blog/posts/benchmarks/ (Hamel Husain and Antaripa Saha, Dec 17, 2026). Opinion/analysis post that collects other people's audits, so everything is secondhand to the post.
Facts: Epoch AI's review lists 19 benchmarks, 12 rated Flawed and 7 Verified; OpenAI stopped reporting SWE-bench Verified after finding models could reproduce gold patches from memory; Auto Benchmark Audit flagged major defects in 25.7% of 34,285 tasks across 168 benchmarks; a harness change alone swung one model 34 points (34% to 68%) on SWE-bench Verified Mini (Zhang et al.); the authors advise private, task-specific evals instead of leaderboard scores. Caveats: authors say it is a sample of "the tip of the iceberg", mostly incentive mismatch, not deliberate cheating; leakage figures measure different things, do not compare them. Fit 3: strong "don't trust the chart" hook but abstract to visualise.

## Other topics logged (not chosen)
- Qualcomm confirms global layoffs and cuts 5% of Alphawave over memory crunch: Reuters Dec 18 (blocked, unopened). Unverified - do not use.
- Bain-owned data centre drops a second US-tied tenant: Bloomberg Dec 18 (blocked); export-control flavor. Skip.
- Newsweek class action against OpenAI over training data: PYMNTS Dec 17, unopened. Fit 2, legal.
- Nous Research Hermes agent on iOS/Android: nousresearch.com, unopened. Fit 2.
- India deep-tech funding $3.1B, rounds down 42%: TechCrunch Dec 17, unopened. Fit 2.
- Apollo Research "three AI models secretly sabotaged their retraining": listed on aiweekly, undated, not opened. Could be strong; check next run.

## Notes for Writer
Concrete daylight, people-doing-something visuals work better than abstract screen queries (see visual lists above). Put "the company says" on every number in the firmware topic.
