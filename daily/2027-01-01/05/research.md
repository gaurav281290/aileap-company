# Research — 2027-01-01 05 (+07)

Access: trends24 (US) 403; Google Trends showed no list; interest rests on Hacker News (HN, a developer audience). No video was watched; supply is judged from YouTube search titles. x.com not opened. Source dates are the publishers' own (still Dec 31 in the US).

Neither pick passes all six. Both are FALLBACKS. Q1 proven interest, Q2 big enough audience, Q3 fits ours, Q4 demand beats quality supply, Q5 growing, Q6 we add something new.

## Pick 1 — Long (~60 s): Codex app sent local code changes with analytics off (FALLBACK: fails Q4, unproven)

Angle: you switched analytics off and a bug sent code changes anyway. What OpenAI says, what is still unknown, and one practical check for your secrets.

| Q | Answer | Evidence and limit |
|---|---|---|
| 1 | Pass | HN 1,209 points, 426 comments: https://hn.algolia.com/api/v1/search?tags=story&query=ChatGPT%20Desktop%20uploads%20local%20code%20analytics (opened this run; posted Dec 31) |
| 2 | Pass | "more than 5 million weekly active users" of Codex: https://openai.com/index/codex-for-knowledge-work/ (Jun 2, 2026). Number affected unknown |
| 3 | Pass | AI, privacy, practical step |
| 4 | Fail (unproven) | A YouTube-limited search this run showed no video on the bug; a related one on Codex data and training exists (https://www.youtube.com/watch?v=nz-RHaPK6zI). Story is hours old, so absence is not proof. Text coverage is plentiful |
| 5 | Pass | HN 1,009 points earlier in the scouts, 1,209 now |
| 6 | Pass (low) | Plain known/unknown split plus a secrets check |

Checked facts
1. OpenAI's Tibo Sottiaux said on Dec 31 that a June bug in the Codex app sent local code changes to OpenAI's servers after a turn, even with analytics off. https://api.fxtwitter.com/thsottiaux/status/2138705110570336332 (Dec 31, mirror of his X post)
2. He said that code path skipped the relevant checks. https://casrai.org/news/chatgpt-app-sent-code-changes-openai-analytics-off-bug-since-june-2026 (Dec 31)
3. OpenAI says the feature is now disabled and its servers discard the events. Same X mirror; CASRAI (Dec 31).
4. OpenAI says the training opt-out was enforced on the server. Same two sources. This is OpenAI's statement; outside tests cannot check it.
5. In a relayed follow-up, he said the data "was stored without processing" and was being deleted. https://news.sulat.com/2027/01/01/codex-app-git-diffs/ (Jan 1); https://hn.algolia.com/api/v1/search?tags=comment,story_51133672&query=thsottiaux (Dec 31)
6. Same relayed follow-up: OpenAI will keep no record of what was in it, so it cannot tell users what was collected. Same two sources.
7. He said OpenAI will audit for other gaps and publish the list of analytics it collects when the setting is on; CASRAI says no date was given. CASRAI (Dec 31).
8. A developer testing Codex Desktop for Linux on Dec 30 (version 26.1218.102019) reported raw Git diffs from modified and untracked files sent to an analytics endpoint with analytics off. https://github.com/openai/codex/issues/71902 (Dec 31)
9. His test used fake credentials; they appeared in what was sent. A Git-ignored test file was not sent. Same issue (Dec 31).
10. He reported no evidence of retention or training use from his test. Same issue (Dec 31).

Practical step (our advice, not OpenAI's): if a password or key sat in a changed or untracked file that was not Git-ignored while you used the app, consider replacing it; keep secrets in ignored files. An ignored file was left out in one test only, so do not promise it protects anything.

Unverified — do not use
- That chats leaked, code was used for training, or any real key was exposed or misused.
- Affected plan types (Free, Plus, Pro, Team; not CLI or API key). This is Mooth's report, not confirmed by OpenAI.
- "256 files / 1 MiB" as an OpenAI figure (Mooth's test only). Number of users affected.
- That deletion is complete (OpenAI said it was in progress).
- That every Codex product was affected; say "the Codex app".

Filmable scenes: hand flipping a switch off on a laptop; laptop screen of generic code; files moving on a screen; person frowning at a laptop; sticky note with a password on paper; hand crossing it out and writing a new one; person reading a phone; blank paper with a question mark.

## Pick 2 — Short (35-50 s): WhatsApp encrypts your messages, not everything about you (FALLBACK: fails Q4, Q5 unproven)

Better supported than the age-range Short (it passes Q1). Angle: encryption covers what you say; WhatsApp's own policy lists other things it collects. The policy facts hold on Jan 2-3.

| Q | Answer | Evidence and limit |
|---|---|---|
| 1 | Pass | HN 432 points, 159 comments on the Symbolic report: https://hn.algolia.com/api/v1/search?tags=story&numericFilters=created_at_i%3E1798675200,points%3E60&hitsPerPage=60 (opened this run) |
| 2 | Pass | General WhatsApp users; size not re-sourced this run, so state no user number |
| 3 | Pass | Tech and privacy, practical |
| 4 | Fail | Several videos on WhatsApp metadata already exist: https://www.youtube.com/watch?v=vgVI5Ba9Trc , https://www.youtube.com/watch?v=-Sq-2dgfatc |
| 5 | Unproven | 419 points in the scouts, 432 now; nearly flat. Several outlets covered it Dec 30-31 |
| 6 | Pass (low) | Sticks to the company's own policy and says what a privacy setting does not do |

Checked facts
1. A Dec 30 report by Symbolic Software, a Paris cryptography consultancy, on WhatsApp for Mac said: "We found no break in WhatsApp's end-to-end encryption." https://symbolic.software/blog/2026-12-30-whatsapp/ (Dec 30)
2. WhatsApp's policy: "We do not retain your messages in the ordinary course of providing our Services to you." https://www.whatsapp.com/legal/privacy-policy (effective Jan 4, 2021; US view, opened this run)
3. It collects information about your activity, including "the time, frequency, and duration of your activities and interactions". Same page.
4. It lists "whether you are online, when you last used our Services". Same page.
5. It collects device and connection information, including IP address, language and time zone. Same page.
6. It uses IP addresses and phone number area codes to estimate general location. Same page.
7. It can collect group details such as group name, picture and description. Same page.
8. It says of information shared with other Meta companies: "We may use the information we receive from them, and they may use the information we share with them". Same page.
9. Privacy Checkup is under Settings > Privacy > Privacy Checkup (on some phones open the three-dot menu first). https://faq.whatsapp.com/143990998547188 (undated, opened this run)
10. It lets you set who can add you to groups and who sees your profile photo, last seen and online status. Same page; https://faq.whatsapp.com/3307102709559968

Important limit: these settings control what other people see. No source says they stop WhatsApp collecting the data. The script must say so, or not imply otherwise.

Unverified — do not use
- That WhatsApp or Meta receives Symbolic's 198-field per-chat record. No upload was shown, its switch "defaults to off", and Symbolic could not confirm several events reach servers: https://news.sulat.com/2026/12/31/whatsapp-metadata-logging/ (Dec 31). Safest to leave the 198 figure and its details out.
- "Meta reads your messages"; that encryption is broken or fake.
- That the same policy wording applies in Europe (there is a separate EEA policy).
- Any Meta reply: Sulat found none; do not say Meta refused to comment.
- Do not title or hook it as a new change. The policy dates from 2021.

Filmable scenes: two people texting on phones; sealed envelope with writing on the outside; clock beside a phone; calendar page; person looking at a map on paper; group of friends with phones; finger tapping a generic settings screen; person putting the phone down and thinking.

## Not picked
- California age range (fails Q1, Q4, Q5): kept in company/scouts/2027-01-01.md as the reserve; not re-checked this run.
