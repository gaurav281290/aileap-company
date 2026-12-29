# Research — 2026-12-30 05:00 (+07)

It is still Dec 29 in the US. Every source below was opened this run.

**Result: no topic clearly passes all six. Both picks are the Manager-permitted fallbacks.**

| Slot | Topic | Status |
|---|---|---|
| Short (35-50 s) | Codex previews iPhone apps from an iPhone | FALLBACK (fails Q4, Q5) |
| Long (~60 s) | 1931 works go free in the US on Jan 1: what stays locked | FALLBACK (fails Q4) |
| Alternate, Manager's call | Gemini 4 code theft | Q5 now passes; only Q4 unproven. Not one of the two named fallbacks |

## Re-checks
- Gemini: HN 1,402 points, 728 comments, up from 1,148 / 601 at scouting (Q5 now passes). Three YouTube-only searches surfaced no video on the theft, but many news outlets have it and search lags, so Q4 is unproven. https://hn.algolia.com/api/v1/search_by_date?tags=story&numericFilters=created_at_i%3E1798488000,points%3E60&hitsPerPage=80
- Codex help page: wording holds, shows "Updated: yesterday". https://help.openai.com/en/articles/20001545-using-codex-cloud
- Codex interest: X post now about 5.5M views (4.98M at scouting). Views are cumulative, so this does not prove growth. Q5 stays fail. https://doomers.ai/launches/openai-preview-iphone-apps
- Public domain: Wikipedia views 579 (Dec 20), 934 (Dec 26), 1,159 (Dec 27), 1,832 (Dec 28). No Dec 29 figure available. HN 588 (581 at scouting). https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/2027_in_public_domain/daily/20261220/20261229 ; https://hn.algolia.com/api/v1/search?tags=story&query=public%20domain%202027

## Short: Codex iPhone preview (FALLBACK)

Angle: "You can now try an iPhone app you described, from your iPhone. There is one catch." Audience fit: what a paid plan does and does not get you.

Facts and numbers Writer may use:

| # | Fact | Source (date) |
|---|---|---|
| S1 | OpenAI announced: "You can now build and preview iPhone apps from your iPhone." (Dec 28) | https://community.openai.com/t/build-and-preview-iphone-apps-from-your-iphone/1450446 (Dec 28) |
| S2 | It needs Codex Cloud access on ChatGPT Plus, Pro or Business | https://help.openai.com/en/articles/20001545-using-codex-cloud (updated "yesterday") |
| S3 | You can try an iPhone or iPad app in your browser without setting up Xcode | same help page |
| S4 | Steps: in a cloud task, describe the app and ask Codex to show a preview; try the controls; tell Codex what to change | same help page |
| S5 | To view it on your phone, sign in with the account that owns the cloud environment and open the private link from the chat | same help page |
| S6 | Opening the link does not install the app | same help page |
| S7 | Building, signing and installing the real app needs a Mac with Xcode | same help page |
| S8 | Cloud environments are created and published on desktop or web | same help page |
| S9 | Android and Apple Watch previews are not supported | same help page |
| S10 | Previews run in a browser and support a subset of Apple's SwiftUI | https://siliconangle.com/2026/12/28/openais-codex-cloud-adds-support-for-live-app-previews-on-iphones-and-ipads/ (Dec 28) |

Filmable: typing on a phone (S4), tapping through a screen (S4, S5), paying with a card (S2), paper app sketch (S4), laptop on desk (S7, S8).

Cautions:
- Say "preview" or "try", never "build and install from your phone alone". Title should not promise a finished app.
- Say "paid plans" or name Plus, Pro, Business. No price was checked, so give none.
- First setup is not phone-only (S8). Say so if the script says "from your phone".
- Unverified, do not use: usage limits, speed, app quality, App Store publishing.
- The X view count is a marketing site's figure; keep it out of the script.

## Long: 1931 works and the US public domain (FALLBACK)

Angle: "Dracula goes free in the US on Jan 1. Check what is still locked before you use it." Countdown order, the song trap last.

Source for L1-L12: https://cspd.law.duke.edu/publicdomainday/2027/ (Duke Center for the Study of the Public Domain, 2027 page, opened Dec 30 +07; no publish date captured).

| # | Fact |
|---|---|
| L1 | On January 1, 2027, works from 1931 enter the US public domain |
| L2 | Under the 95-year term, 1931 works were protected through 2026 |
| L3 | Films include Dracula, Frankenstein, City Lights, M, The Public Enemy, Dr. Jekyll and Mr. Hyde |
| L4 | Books include Pearl Buck's The Good Earth, Virginia Woolf's The Waves, Agatha Christie's The Sittaford Mystery |
| L5 | Public domain works can be copied, shared, adapted and built on without permission or fee |
| L6 | "Later versions of these works—adaptations, movies, or translations—may still be copyrighted." Protection covers their newly added material; the 1931 original stays free |
| L7 | Sheet music and lyrics published in 1931, such as "As Time Goes By" and "Minnie the Moocher", enter. Recordings of them have a separate copyright |
| L8 | Sound recordings entering in 2027 are those first published in 1926, not the artists' later recordings |
| L9 | The famous performance of "As Time Goes By" in Casablanca (1942) stays copyrighted until 2038 |
| L10 | A 1931 Mickey Mouse book has a duck named Donald Duck, but it is not the familiar Donald, who enters in 2030 |
| L11 | Other countries differ: many, including EU members, use life plus 70 years. The Sittaford Mystery is free in the US in 2027 but stays copyrighted elsewhere until 2047 |
| L12 | Trademark is separate and can still matter for characters |

Filmable: calendar on desk (L1, L2), person reading a book (L4), person typing or editing on a laptop (L5, L6), paper sheet music on a desk (L7), person listening on a phone (L8, L9), person checking a phone or paper (L11, L12). The topic is about films, so do not ask for film characters, film clips, posters, reels or records.

Cautions:
- Always say "in the US". Never "Dracula is free everywhere".
- Say "the 1931 films". Not every Dracula or Frankenstein version is free.
- Do not reproduce song lyrics. Do not use film clips or music.
- No advice on trademarks or YouTube copyright claims beyond L12.
- Unverified, do not use: Frankenstein green skin or neck bolts (not on the page); any claim about the novels; Universal trademarks.

## Alternate Short: Gemini code theft (use only if the Manager swaps it in)

| # | Fact | Source (all Dec 29) |
|---|---|---|
| G1 | On Dec 24-25 an attacker used a vulnerability involving an employee credential to copy code from versions of Gemini 4 Hydrogen and Gemini 4 Carbon, from a cloud testing environment | https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/ |
| G2 | Google: "There are no signs of model tampering, insider involvement, or unauthorized access to customer, user, or training data." | same |
| G3 | Google says it blocked the access, is working with law enforcement, and products continue to operate normally | same |
| G4 | Google's post does not use the word "weights" | same |
| G5 | The amount of code taken and the attacker's identity are not disclosed | https://thenextweb.com/news/google-gemini-4-code-stolen-hydrogen-carbon-breach |

Cautions: do not say model weights were or were not taken. Say "Google says". Do not give Hydrogen or Carbon release dates or availability details (NBC and TNW differ on Carbon). Filming is weak apart from people checking Gemini on a phone or laptop.
