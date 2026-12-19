# Research playbook

Living notes. Add `- YYYY-MM-DD: lesson (evidence: result or link)`. Newest at the bottom.

## Lessons
- 2026-12-18: Google Trends pages do not render through plain fetches; use trends24 for X and WebSearch for news. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: Aggregator digests can mix up details; confirm numbers on the primary report (e.g. Bloomberg, Reuters, the company blog) before passing them on. (evidence: Mac pipeline runs 2026-12-06..18)
- 2026-12-18: Searches for a company's latest earnings often return last year's report with the same quarter name (Micron FQ1-26 vs FQ1-27); match the fiscal year and numbers against the SEC filing before using any secondary article. (evidence: Micron search returned the $13.64B Dec 2025 report; the 8-K shows $63.6B for Dec 17, 2026)
- 2026-12-19: Aggregator counts can conflict with the primary wire (aiweekly said ~40 state unemployment systems hit via WSJ; AP via KOMO said 17); drop the number unless the primary opens. For event previews, use the organizer's own page (ces.tech) over blog previews. (evidence: komonews.com Dec 11, ces.tech/attend/keynotes)
- 2026-12-19: Market-cap and valuation figures differ by share-count method (Anthropic debut peak above $2T in some outlets vs $1.52T on StockAnalysis's shares-outstanding count); name the outlet and method in the research note. Search engines often miss same-day items, so a single opened source needs a hedge. (evidence: stockanalysis.com Dec 18 vs search results for Nov 19 debut)
- 2026-12-19: A model page on one aggregator (artificialanalysis.ai "Muse Glimmer 1.5") conflicted with every other source (only a 30B Aug release found); search the name once elsewhere before listing a model as news. Also search CVE numbers: a different-month ServiceNow flaw had similar wording but different IDs. (evidence: 21:00 run searches)
- 2026-12-18: aiweekly.co/alerts gives a fresh, dated headline list with primary links; open each linked source before use, since Reuters and Techmeme block fetches and aggregator-only items (e.g. Google ad-agent ban) could not be confirmed on Google's own change log. (evidence: 22:00 run, CNBC and SiliconANGLE opened; Ad Manager change log had no matching entry)
