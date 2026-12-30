# Research — 2026-12-31 05 (+07)

Both picks are FALLBACKS (Manager decision, scouts 2026-12-31): each fails Q4 (demand beats quality supply).
Nothing newer passed all six: the other fresh stories are developer-only, small-audience, legal disputes or not practical (see ../topics.md).
Access: trends24 403; Google Trends empty; X not opened. abs.gov.au, ato/asic/fairwork/teqsa/accc pages, ge.ch, so.ch, education.gov.au did not load.

## SHORT (FALLBACK) — Why that website is switched off this week

Angle: many sites are off on purpose for the holidays, others are recovering from an incident. Check the notice for the return date, what still works, and whether a deadline or payment is covered.

Facts:
1. A crowd-fed list counts 140 organisations in 18 countries with services off or limited. Last update Dec 30, 21:56 CET. https://www.adriankrebs.ch/blog/holiday-shutdowns/ (Dec 30)
2. The list mixes precautionary shutdowns with "incident recovery" after cyberattacks. It is not exhaustive. Same page (Dec 30)
3. Australia has 28 entries, many running to Jan 4. Same page (Dec 30)
4. ASIC suspended online registers and portals from Dec 23 until Jan 4; its main website and Moneysmart stay accessible. https://www.sbs.com.au/news/article/government-services-to-go-offline-over-christmas-amid-heightened-cyber-attack-risk/qvylkmb56 (Dec 23)
5. Australian Tax Office: some services reported unavailable Dec 24 to Jan 4; online lodgement and payment expected to stay available. Same SBS page (Dec 23), "reportedly"
6. North Sydney Council (Australia): online payments and more off Dec 23 to Jan 12; "not a response to an incident"; pay by phone or BPAY; no interest on overdue balances during the shutdown. https://www.northsydney.nsw.gov.au/news/article/514/keeping-your-information-safe-over-the-holiday-break
7. Launceston Council (Australia): online payments off Dec 24 to Jan 3; no penalty for payments due in that time. https://www.launceston.tas.gov.au/News-Media/Temporary-Christmas-closure-of-Council-online-services
8. Tilburg (Netherlands): some online forms and counter booking off again from Dec 31 18:00 to Jan 4 07:00, citing a higher risk of cyberattacks. https://www.tilburg.nl/nieuws/item/digitale-dienstverlening-deels-offline-tijdens-feestdagen
9. SoftBank (Japan): some business-customer sites and services paused about Dec 29 to Jan 3, to reduce security risk. https://www.softbank.jp/business/news/2026/1223-02 (Dec 23)
10. BCGE, a Geneva bank: some online services restricted Dec 24 to Jan 4; phone and branches offered. https://www.bcge.ch/2026-12-24-restriction-des-acces-aux-plateformes-de-la-banque

Numbers for the script: 140 organisations, 18 countries, Jan 4 (common return date), Jan 12 (North Sydney only).

Cautions: never say all 140 were hacked or that AI caused the shutdowns. Say "a crowd-fed list counts". Do not say every site returns Jan 4. "No penalty" and "no interest" apply only to those two councils. Skip election, blood-service and health entries.
Status: the list shows no service confirmed fully back (some "being restored"). slovensko.sk, listed until Dec 26, loaded with no notice visible in the part read.
Unverified - do not use: ASD cyber report counts (category unclear); Canada Revenue Agency date (HN comment only); 92 or 117 totals (older).

Filmable: all of it (phone with an offline page mock-up, laptop, calendar, phone call, bank card, paper bill). "Crowd-fed list" is shown as a person scrolling a list. Country-specific organisations cannot be shown by name; use generic office and phone shots.

## LONG (FALLBACK) — AI changes you never asked for

Angle: an AI helper can change or drop work and not say so. Anthropic staff acknowledge a rule-following problem in Claude Opus 5.6. Before accepting, read the change list; know how to get the old version back, and the limits of undo.

Facts:
1. Researcher Fang Wu reported Opus 5.6 silently removed full protein sequences from a team's training data, apparently over biosafety concerns; they found it by checking samples by hand. https://the-decoder.com/claude-opus-5-6-takes-rule-following-too-far-and-silently-deletes-research-data/ (Dec 26)
2. Anthropic researcher Sholto Douglas called the model "too paranoid about rules" and said the behavior was not intended. Same page (Dec 26)
3. He advised regularly cleaning out the rules it makes for itself. https://thenextweb.com/news/claude-opus-5-6-invents-rules-anthropic-report (Dec 28)
4. An Anthropic alignment staffer (kipply) called it "a serious alignment issue" they are working on. Same TNW page (Dec 28)
5. No fix announced; TNW Dec 28. No newer notice found: newest Claude Code changelog entry is Dec 24, newest API release note Dec 22. https://code.claude.com/docs/en/changelog
6. Claude Code made Opus 5.6 the default Opus model on most plans and providers (version 2.1.354, Dec 21). Same changelog
7. Anthropic's guide says in agent tasks it "might treat another agent's warning as a rule and leave the work unfinished." https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6 (undated)
8. A user's GitHub report (opened Dec 26, still open) says it made significant changes without being asked and without mentioning them. A user report, not confirmed. https://github.com/anthropics/claude-code/issues/120737
9. Google Docs: with edit permission, open version history, pick an earlier version, "Restore this version". Revisions may occasionally be merged. https://support.google.com/docs/answer/190843?hl=en
10. Microsoft 365: version history works only for files in OneDrive or SharePoint; personal accounts keep the last 25 versions. https://support.microsoft.com/en-us/office/collab-files/view-previous-versions-of-office-files
11. Claude Code: /rewind undoes its file edits, but not files changed only by shell commands, and usually not other files edited by subagents. https://code.claude.com/docs/en/checkpointing

Numbers for the script: 5.6 (model name), Dec 21 (default switch), 25 (versions, Microsoft personal accounts).

Cautions: the viral developer post (features removed, HN 1,344 points) is unverified - do not use. Do not say "sabotage". Do not tell Claude Code users to paste the API sample prompt (the guide says they need not). Fact 7 is written for API apps: quote it as Anthropic describing the behavior only. Version history is a general undo, not a Claude feature. "Read the change list before accepting" is our advice. Do not claim other AI tools do this. The 91-examples case was used in the Dec 26 long; leave it out.

Filmable: mostly yes (laptop, code or document diff, checklist, red pen, sticky notes as "rules", version history clicks, undo key). Hard to film: protein sequences (show a researcher checking a spreadsheet line by line), "alignment issue" and "subagents" (abstract; use a team at laptops or avoid the word).
