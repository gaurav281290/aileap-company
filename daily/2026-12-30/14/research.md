# Research — 2026-12-30 14:00 (+07)

It is Dec 30, about 03:00 US Eastern. "Opened" means fetched this run (WebFetch returns a small model's reading of the page, so quotes are as that reading gave them). "Search only" means seen in a search summary.

**Result: no topic passes all six. Both picks are fallbacks, each failing Q4 (demand beats quality supply).**

| Slot | Topic | Status |
|---|---|---|
| Short (35-50 s) | Google says an attacker copied Gemini 4 code | FALLBACK, fails Q4 |
| Long (~60 s) | You turned AI training off: what can still be used (Claude, ChatGPT) | FALLBACK, fails Q4 (Q1 and Q5 pass only weakly) |
| Alternate Short | Gemini student offer ends Dec 31 | FALLBACK, fails Q4; Q1, Q2, Q5 weak |

Access: trends24 403; Google Trends showed no list.

## Short: Gemini code theft

Angle: "Someone copied code from two Gemini models. Was your data touched? Here is what Google says, and what it has not said."

| Q | Answer | Evidence |
|---|---|---|
| 1 | Pass | HN 1,633 points, 822 comments: https://hn.algolia.com/api/v1/search?tags=story&query=Unauthorized%20exfiltration%20testing%20environment (opened) |
| 2 | Pass | Gemini is a mass consumer product (judgement, no user figure checked) |
| 3 | Pass | AI, security |
| 4 | **Fail** | A YouTube search surfaced at least four news videos or Shorts on the theft, e.g. https://www.youtube.com/watch?v=U251-N_GdOI (search only, none watched) |
| 5 | Pass | HN 1,148 then 1,402 then 1,633 over about 11 hours |
| 6 | Pass, low | A plain "said / not said" split |

Facts:

| # | Fact | Source (date) | Seen |
|---|---|---|---|
| G1 | On Dec 24 and 25, 2026 there was an intrusion into "a standalone cloud testing environment hosting Gemini models" | https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/ (Dec 29) | opened |
| G2 | The attacker used a vulnerability involving an employee credential to get copies of code from two models, Gemini 4 Hydrogen and Gemini 4 Carbon | same | opened |
| G3 | Google: "no signs of model tampering, insider involvement, or unauthorized access to customer, user, or training data" | same | opened |
| G4 | Google says it blocked the access, is working with law enforcement, and products continue to operate normally | same | opened |
| G5 | Google says it saw no sign the attacker reached its other models, including unreleased ones | same | opened |
| G6 | Alphabet also disclosed it in an SEC filing | https://www.cnbc.com/2026/12/29/google-says-attacker-stole-code-of-gemini-ai-models-in-cyber-breach.html (Dec 29) | opened (filing itself not opened) |
| G7 | Google has not said whether model weights (the learned numbers that let a model run) were taken | https://thenextweb.com/news/google-gemini-4-code-stolen-hydrogen-carbon-breach (Dec 29) ; https://www.yahoo.com/news/us/articles/fbi-probes-theft-googles-gemini-210307748.html (Dec 29) | both opened |
| G8 | Who did it is not disclosed | TNW, same link (Dec 29) | opened |

Cautions:
- Say "Google says". Say "code", not "the models were stolen". Never say weights were or were not taken.
- "No signs of" is not "your data is safe". Keep Google's wording.
- No advice to change passwords or delete Gemini: no source says so.
- Leave out the FBI. Yahoo reports an investigation via the FT, but the FBI neither confirms nor denies it.
- Unverified, do not use: that the filing calls the impact "material"; any suspect country; release status of Hydrogen or Carbon.

Filmable: person checking a phone at a kitchen table (G3), hands typing on a laptop (G2), a login screen on a laptop (G2), person reading news on a phone (G1, G7), padlock on a keyboard, lines of code on a screen.

## Long: what an AI training opt-out does not cover

Angle: "You turned training off. Two things can still send a chat back." Order: how to switch it off, then the catches, then what helps (no rating, incognito or temporary chat).

| Q | Answer | Evidence |
|---|---|---|
| 1 | Pass, low | HN "Anthropic ignores training opt-out if your account is flagged for safety review", 99 points, 17 comments: https://hn.algolia.com/api/v1/search?tags=story&query=training%20opt-out%20flagged&numericFilters=created_at_i%3E1798400000 (opened) |
| 2 | Pass | Chatbot users are a large audience (the scouts cite Pew, 49% of US adults; not re-opened, do not use the figure) |
| 3 | Pass | AI, privacy, practical |
| 4 | **Fail** | The scouts found plentiful opt-out videos, including the thumbs-up catch, e.g. https://www.youtube.com/watch?v=a20O9uD0LWM (search only). My search today surfaced none on the feedback exception, which is not proof of a gap |
| 5 | Pass, weak | HN 61 then 90 then 99; slowing |
| 6 | Pass | Both services' catches and the steps in one place |

Facts:

| # | Fact | Source (date) |
|---|---|---|
| P1 | Claude's policy: "Even if you opt-out, we will use Inputs and Outputs for model improvement" in two cases | https://www.anthropic.com/legal/privacy (effective Dec 10, 2026) |
| P2 | Case one: your conversations or account are flagged for safety review, "to improve our ability to detect harmful content" | same |
| P3 | Case two: you explicitly reported the material, for example through the feedback mechanisms | same |
| P4 | When you give feedback, Anthropic may store the entire related conversation | same |
| P5 | Claude switch: Settings, then Privacy, then "Help Improve our AI models" | https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings (no date captured) |
| P6 | Turning it off covers future training; data stays in training already started and in models already trained | same |
| P7 | Claude incognito chats are not used to improve Claude, even with the setting on | https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training (dated March 16, 2026) |
| P8 | ChatGPT switch: Settings > Data controls > turn off "Improve the model for everyone"; new conversations are then not used | https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance ("Updated: 2 days ago") |
| P9 | ChatGPT: even after opting out, a thumbs up or down may let OpenAI use the entire conversation tied to that feedback for training | same |
| P10 | ChatGPT Temporary chats are not used to improve models while they remain temporary | same |

All pages above were opened this run.

Cautions:
- P1 and P2 are Claude only. Do not say ChatGPT has a safety-flag exception, or that it has none.
- "Can be used", not "is used" or "Anthropic ignores your opt-out" (that is the HN headline, not our claim).
- Policy text is for consumer use; do not apply it to work or school accounts. No business claims in the script.
- The Claude switch may be labelled "Model Improvement" on some screens (the March page uses that name). Say "the training switch in Privacy settings".
- Do not promise that avoiding ratings or using incognito keeps a chat private; it is only about training.
- Leave Gemini out: the opened help page (https://support.google.com/gemini/answer/13594961?hl=en) gave a setting name ("History") that may be out of date.
- Claude was also in the Dec 28 device-check video. This is a different topic; do not link the two.

Filmable: person tapping phone settings (P5, P8), person flipping a switch on a phone, thumb hovering on a phone screen (P3, P9), typing on a laptop at a desk (P1), person reading a printed page (P1, P2), person closing a laptop (P6).

## Alternate Short: Gemini student offer (Manager's call)

Use if a free-plan deadline is preferred. It is also about Gemini, so swap it for the theft, not for the opt-out long.
Q1 weak (no HN story found; videos show supply more than demand), Q2 weak (US college students only), Q3 pass, Q4 fail (many videos, search only), Q5 weak (deadline tomorrow, no trend figure), Q6 pass (the billing catch).

| # | Fact | Source (date) |
|---|---|---|
| T1 | "Redeem until December 31, 2026" | https://gemini.google/students/ (opened; no date) |
| T2 | US offer: eligible college students 18+ get 12 months of Google AI Pro | https://gemini.google/students/ ; https://blog.google/innovation-and-ai/products/gemini-app/student-offer-google-ai/ (Aug 19) |
| T3 | A valid payment method is required; unless cancelled it charges $19.99/month after the trial | gemini.google/students/ |
| T4 | Students whose 2025 AI Pro trial expired can also qualify | gemini.google/students/ |
| T5 | AI Pro includes 5 TB storage | blog.google post (Aug 19) |
| T6 | Cancel path on a computer: one.google.com, Settings, Cancel membership | https://support.google.com/googleone/answer/16476811 (search only; open before use) |

Cautions: say "US college students"; do not state the deadline's time zone; other countries get a different plan. Filmable: student at a desk with laptop, payment card in hand, calendar, phone.
