# Research — 2026-12-19 21:00 (+07)

Access: trends24 403; Google Trends not tried (does not render); Reuters/Bloomberg blocked. Used aiweekly.co/alerts (page dated Dec 19, 2026) as the headline list, then opened sources. Excluded (covered in the last 3 days): Gemini Helium, Rattle, ClickHouse, firmware exploits, GPT-Live-1.2, CES 2027, AI toys, Anthropic $2T, Micron (published 12-18), Nano Banana 3 (published 12-11), Perplexity, Oracle, Nvidia China. Scout idea "Siri caps" kept only as backup (Siri covered 12-08 and 12-17).

## LONG (~60 s): Microsoft moves its quantum-safe encryption deadline to the end of 2027 (fit 4)
Angle: Microsoft has now pulled its target for protecting its products against future quantum attacks forward twice this year, 2033 to 2029 in June and 2029 to end of 2027 on Dec 18, and its CEO ties it to AI progress. What it means for normal users: nothing to do today; companies are being told to inventory and patch. Not a copy of our Dec 6 encryption long: this is the company deadline change, not the NSA warning.
Facts:
1. Microsoft now aims to protect its products and services against quantum attacks on encryption by the end of 2027, up from 2029. CNBC (Jordan Novet), Dec 18, 2026. https://www.cnbc.com/2026/12/18/microsoft-post-quantum-cryptography.html
2. In June 2026 Microsoft had moved its target from 2033 to 2029. CNBC, same URL. The June 30, 2026 Microsoft blog (Mark Russinovich) states the 2029 target ("transition products and services to PQC by 2029"); the page I opened does not mention 2033, so use "June: 2029" from Microsoft and "from 2033" only as "CNBC says". https://microsoft.com/en-us/security/blog/2026/06/30/microsoft-advances-quantum-safe-security-as-the-risk-timeline-shifts
3. Satya Nadella on X, per CNBC: "As we advance the AI frontier, we must advance safety and security with equal urgency." (CNBC Dec 18; short quote, attribute to CNBC.)
4. Microsoft guidance by Russinovich (CNBC Dec 18): move workloads off on-premises data centers, install patches quickly, inventory protocols and algorithms in use, isolate vulnerable systems. He wrote "The process to accelerate our timeline is underway"; Microsoft will share its plan and roadmap in late January 2027.
5. Background (CNBC): the NSA said earlier in December it was urging vendors to speed up post-quantum timelines after AI labs disclosed discoveries that could threaten existing systems; Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle backed the guidance in a joint statement. Dec 3 AP coverage (ITV page, search summary only, page timed out when opened) gives the same eight companies; NSA/CISA statement text itself not opened.
6. Microsoft has worked on post-quantum cryptography since 2014 (CNBC).
Uncertain: "Anthropic and OpenAI disclosed AI-enabled math breakthroughs" and "crypto sold off" are CNBC lines only; the NSA assessment that there is no immediate widespread threat came from a search summary, not an opened page: unverified — do not use. Cloudflare moving its date to 2027 from 2029: search summary only, unverified — do not use. Dario Amodei "60 Minutes" claim: CNBC only, skip.
Visuals (people doing something): IT admin at server rack, engineers reviewing a spreadsheet inventory, office workers installing updates, a calendar flipping to 2027, padlock being locked on a laptop, hands typing in a data center aisle.

## SHORT (35-50 s): ServiceNow patches a critical AI Platform flaw that was already being exploited (fit 3)
Angle: A company sold to run IT and HR workflows for large firms patched a critical hole that let an unauthenticated attacker run code; some customers were hit before the fix. Self-hosted customers must patch themselves.
Facts (all The Hacker News, Dec 18, 2026, https://thehackernews.com/2026/12/critical-servicenow-ai-platform-bug.html):
1. CVE-2026-138442, CVSS 9.3 (critical). Sandbox escape: an unauthenticated user can bypass script sandbox limits and run arbitrary code on an affected instance.
2. ServiceNow said it detected "limited exploitation of this vulnerability prior to remediation" and notified affected customers directly.
3. Not disclosed: when the attacks started, how many organizations were hit, whether they succeeded.
4. Hosted instances are already updated; self-hosted customers and partners must apply the patch or upgrade.
5. Two other flaws fixed at the same time: CVE-2026-133518 (CVSS 6.9, access control) and CVE-2026-129922 (CVSS 8.7, cross-site scripting).
Uncertain: single source; I could not find a second article or ServiceNow's own advisory (a search returned only July 2026 ServiceNow flaws with different CVE numbers, so do not merge them). Say "The Hacker News reports". Do not give patch version names. The CVE number format is as reported; copy it exactly.
Visuals: IT staff at monitors, an admin installing updates, a company office, server room, a hand on a laptop with a warning icon.

## Backup SHORT: Siri AI daily limits, what counts as "advanced" (fit 3; third Siri topic in 11 days)
1. Apple announced Nov 16, 2026 that iOS 27.3 adds daily usage limits for advanced Siri AI requests; basic requests have no limit. 9to5mac, Nov 18, 2026. https://9to5mac.com/2026/11/18/ios-27-3-adds-siri-ai-usage-limits-heres-what-counts-toward-your-limit/
2. Apple's support page gives only two examples of advanced requests, both about using info across apps or composing text from several inputs. 9to5mac.
3. A leaker (pdfu) reportedly found Siri's criteria: multi-step requests, two or more asks in one sentence, summarizing a photo or attachment, bulk changes to emails/notes/files, composing new content. Unofficial; Apple has not published them (9to5mac).
4. Free or 50GB iCloud plans: daily requests fell from 320 (27.2) to 20 (27.3), a 94% drop; 2TB example 960 to 140. Source: Macworld, Dec 1, 2026, measurements by pdfu, from the latest beta, methodology not described. https://www.macworld.com/article/3302811/siri-ais-exact-usage-limits-in-ios-27-3-revealed-get-ready-to-start-paying.html
Uncertain: whether 27.3 is out to the public (Macworld says beta as of Dec 1; nothing newer opened): unverified. Tom's Guide page did not render; iCloud+ price tiers unverified — do not use. Duplicates our 12-08 Siri short ("Cut by 94%"), so only use with a new "what counts" angle.

## Other items checked (not recommended)
- Meta Muse Glimmer 1.5, 30B open weights, Apache 2.0, Intelligence Index 31, 1M context (artificialanalysis.ai page, Dec 18). A search found only the Aug 10, 2026 "Muse Glimmer 30B" (128K context, index 35) and no "1.5": the AA page conflicts with other coverage; unverified, skip. https://artificialanalysis.ai/models/muse-glimmer-1-5
- Neel Nanda leaves DeepMind for METR (Gizmodo via aiweekly, Dec 19, unopened): named person's career move, fit 2.
- Anthropic restricts next Opus model from LLM pretraining research (anthropic.com, Dec 18, unopened); OpenAI Codex oversight study (openai.com Dec 18, unopened). Abstract, fit 2-3.
- FTC/DOJ reverse-acquihire policy statement (ftc.gov Dec 17, unopened) still hard to visualize.

## Notes for Writer
Microsoft long: keep the timeline simple (2033, 2029, end of 2027) and attribute each number. ServiceNow short: every claim "The Hacker News reports".
