# Research — 2026-12-19 03:00 (+07)

Access: trends24 403; Google Trends not tried (does not render); Reuters/Bloomberg blocked. Used aiweekly.co/alerts (Dec 17-18 list), then opened primary sources. Excluded: all topics named by the Manager plus uploads.csv through Dec 18 (also skipped GPT-Live-1.2 as too close to Inkling/Gemini Live voice items, and Nvidia neocloud rules, which was the 22:00 pick).

## LONG (~60 s): Gemini Helium, Google's fast cheap model (fit 4)
Angle: Google's newest model is built to be the quick, cheap worker that runs next to bigger models. What it costs, what Google says it beats, and where a normal person can use it. All numbers are Google's own, so say "Google says".
Source (opened this run): https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/ (Dec 18, 2026, Koray Kavukcuoglu)
Facts:
1. Launched Dec 18, 2026; built for speed and efficiency in high-volume work (many tool calls, parallel subagents, everyday tasks).
2. Price $1.50 per million input tokens, $7.50 per million output tokens; 1 million token context window.
3. At default thinking it matches Gemini Hydrogen's top intelligence score using "over 40% fewer output tokens" (Google).
4. Artificial Analysis Intelligence Index v5.1 at xhigh: 55 vs 50 for Hydrogen (listed in Google's post).
5. Agent test (Arena Agent Arena Index): median cost per task $1.25 vs $2.42 for Hydrogen; median time 43% lower; median cost 17% lower (the post gives both a 17% and a $1.25 vs $2.42 figure; use only the dollar pair, or ask Writer to skip the 17%).
6. Long-context test GraphWalks (256k-1M tokens): 86.8% vs 58.5% for Hydrogen.
7. Prompt-injection test: 1.3% of attacks succeeded vs 3.7% for Hydrogen (Gray Swan, as reported by Google).
8. Where: Gemini API, Google AI Studio, Antigravity for developers; the Gemini app for all users (free users get it through auto model selection when it fits the prompt); AI Mode in Search for Google AI Pro and Ultra subscribers. Default model of the new Gemini agent.
9. Positioned as a fast subagent next to bigger models such as Gemini Neon, which plans and coordinates.
Uncertain - do not use: any "Gemini 4 Helium" leak pages or price claims from orcarouter/kie.ai (unopened or third-party); Hydrogen's own price (not in the post); "beats some larger frontier models" on Zapier AutomationBench 52.0% (Google's wording, no named rival: skip). All benchmarks are company-reported, not independent.
Daylight visuals: a small-business owner at a cafe counter checking a phone while a barista works; a courier or warehouse worker scanning parcels (speed, high volume); a developer and a colleague at a sunny window desk with laptop; a grocery shopper asking a phone while comparing prices; coins/receipt close-up for the cost angle.

## SHORT (35-50 s): Anthropic's Rattle, a language where the proof goes down to machine code (fit 3)
Angle: Anthropic quietly released a research-preview programming language that tries to prove a program is correct all the way down to the bytes the computer runs. Plain explanation: "the compiler's promise is checked, not trusted." Honest framing: research preview, not for real use. Niche for developers, but a clean "AI company builds safer code" story.
Sources (opened this run): https://github.com/anthropics/rattle (README) and https://github.com/anthropics/rattle/commits/main (single commit "Initial release", Dec 17, 2026). aiweekly.co/alerts listed it on its Dec 18 edition. No news outlet opened, so keep wording close to the README.
Facts:
1. First and only commit "Initial release" dated Dec 17, 2026; Apache 2.0 license, copyright 2026 Anthropic PBC.
2. Labeled "Research preview. Not maintained and not accepting contributions." Not security audited; README says not to use for deployment or to verify untrusted code.
3. Rust-like, dependently typed; functions carry requires/ensures contracts that become proofs checked by a proof assistant called AnTT; proofs reach x86 machine code.
4. Stated goals: memory safety by default; debug builds 10x faster than Rust; under 100 ms edit-to-binary in incremental mode (goals, not results).
5. Demo: a verified zlib that decompresses about 1.5x as fast as libdeflate in a preliminary benchmark, with a 500-line specification.
6. AnTT contains over 230,000 theorems from Lean's Mathlib; a Linux boot on a formal x86 model reaches a shell on four processors.
7. Repo showed 5.4k stars, 47 watching, 229 forks when opened (changes fast; say "thousands of stars" or skip).
Uncertain - do not use: that Claude wrote the code (not stated in README); any link to Anthropic's Oct 2026 verification project (search only; not opened); Generalized Riemann Hypothesis proof claim (1.4 GB, "not yet peer-reviewed": skip, easily misread).
Daylight visuals: a developer pair at a bright office window reviewing code on one laptop; a mechanic or engineer inspecting a bolt/gauge with a checklist (checking every part); a bridge inspector or builder on site with a level; a hand ticking off a paper checklist near a sunny desk; a person closing a laptop and walking out of a bright building.

## Other topics logged (not chosen)
- Anthropic UK staff average pay about GBP 1.2M in 2025, mostly stock: Bloomberg Dec 18 (403, unopened). Unverified - do not use.
- Micron $25B HBM packaging plant, Marcy NY, pilot line 2028 (nystateofpolitics Dec 17): not opened; also Micron exclusion. Skip.
- Perplexity for Engineering, 60.2 on Artificial Analysis Coding Agent Index v2.1 (perplexity.ai Dec 17): not opened; Perplexity covered Dec 15. Fit 2.
- FTC/DOJ reverse-acquihire policy (ftc.gov Dec 17): not opened; policy flavor. Fit 2.
- Lutnick chip location-tracker rule "within weeks" (chipdispatch Dec 17): not opened; politics-adjacent. Skip.
