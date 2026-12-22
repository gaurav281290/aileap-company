# Research — production run 2026-12-23 02 (+07)

Both topics are trend picks. Neither passed all six scout questions (company/scouts/2026-12-23.md). No overlap with the last 3 days (scout exclusion list, uploads.csv).

X trends (trends24) returned 403 and Google Trends rendered nothing, so no social trend data.

## Short (~40 s): update your iPhone (iOS 27.3.1)

Angle: a small update with no new features fixes three security flaws, one possibly already used in an attack. Show how to install it. Footage: phone, Settings, charger, laptop, browsing.

Facts
1. Apple released iOS 27.3.1 and iPadOS 27.3.1 on Dec 21, 2026. https://support.apple.com/en-us/150281 (Dec 21)
2. They cover iPhone 11 and later, plus listed iPad models. Same source.
3. There are three security fixes. Same source.
4. One is in MobileBackup: processing a maliciously crafted database may let an attacker run code. Same source.
5. Apple says it is aware of a report that this issue "may have been exploited in an extremely sophisticated attack against specific targeted individuals", on iOS versions before 27.3. https://www.engadget.com/2353512/apples-latest-os-updates-fix-security-flaws-that-may-have-been-exploited/ and https://9to5mac.com/2026/12/21/apple-releases-ios-27-3-1-for-iphone-heres-whats-new/ (Dec 21)
6. Another fix: a website may have been able to see your IP address with Private Relay turned on. https://support.apple.com/en-us/150281 (Dec 21)
7. That leak had come back in iOS 27.3; researcher Tommy Mysk reported it. https://9to5mac.com/2026/12/15/icloud-private-relay-privacy-failure-is-back-in-ios-27-3/ (Dec 15), and 27.3.1 re-fixes it per 9to5Mac Dec 21 (link above).
8. Private Relay comes with an iCloud+ subscription and protects browsing in Safari. https://support.apple.com/en-us/102602 (undated, opened this run)
9. The third fix: an attacker in a privileged network position may have been able to intercept network traffic (certificate validation). https://support.apple.com/en-us/150281
10. Install: Settings, General, Software Update, then Download and Install. Apple advises backing up first and using power and Wi-Fi. https://support.apple.com/en-us/118575 (undated, opened this run)
11. macOS Golden Gate 27.3.1 (Dec 21) has the Private Relay and network fixes, not the MobileBackup one. https://support.apple.com/en-us/150285
12. Older iPhone XS, XS Max and XR got iOS 18.7.13 the same day. https://support.apple.com/en-us/100100 (Dec 21)

Caveats
- Say "may have been exploited" and "targeted". Do not say "hackers are attacking iPhones" or "everyone is at risk". The exploit wording applies to the MobileBackup flaw only.
- Unverified, do not use: whether 27.3.1 fixes the other zero-day a researcher shared last week; whether iOS 26 security updates have ended (MacRumors "appears to"); any claim about who was targeted.
- 27.3.1 is for iPhone 11 and later, so don't say "every iPhone".

## Long (~60 s): Google deleted its own "far fewer people click" post

Angle: a Google Cloud post said the quiet part about AI answers and clicks, was removed, and Google says it was framed too broadly. Then compare with Google's earlier position and Pew's numbers. Footage: laptop, search on phone, writer at desk, coffee/kitchen reading.

Facts
1. Google Cloud published a post titled "Is your website AI-crawler ready? How to optimize content so bots can read it". https://seroundtable.com/google-far-fewer-people-click-through-to-see-the-source-42804.html (Dec 20)
2. It said "Far fewer people click through to see the source." Same source; also https://ppc.land/google-cloud-wants-ai-crawlers-fed-2kb-of-markdown-not-150kb-of-html/ (Dec 20)
3. Of the old deal between websites and crawlers, it said "That contract is breaking." Same two sources.
4. It advised sites to give AI crawlers a Markdown (plain text) version of each page. https://searchenginejournal.com/google-cloud-markdown-llms-txt-ai-crawlers/602331
5. Its example: a product page about 150 KB as HTML, 2 KB as Markdown, before compression. Same source.
6. Google removed the post on Dec 20. Same source.
7. A Google spokesperson said it was "framed too broadly and didn't reflect Google Search's guidance", and apologized for an "editorial lapse". https://techcrunch.com/2026/12/21/google-blames-editorial-lapse-for-deleted-blog-post-on-ai-search-and-traffic-declines/ (Dec 21); quote also in seroundtable.
8. In Aug 2025, Google's Search head Liz Reid wrote that total organic click volume had been "relatively stable year-over-year" (company claim, no figures given). https://blog.google/products/search/ai-search-driving-more-queries-higher-quality-clicks/ (Aug 6, 2025)
9. Pew: people clicked a regular result on 8% of search visits with an AI summary, against 15% without one. https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ (Jul 22, 2025)
10. Pew: only 1% of visits with a summary had a click on a link inside it. Same source.
11. Pew's data: 900 US adults, browsing in March 2025. Same source.

Caveats
- The deleted post spoke about AI answer engines in general. Do not say "Google admitted its AI Overviews cut traffic".
- Do not say why Google deleted it beyond Google's own statement.
- Pew is from 2025, shows an association, not cause, and used a volunteer panel. Say "a 2025 Pew study". Google has criticized such studies.
- The post's publish date differs (Dec 15 SEJ, Dec 16 PPC Land). Say "last week" or give no date.
- Unverified, do not use: any current traffic-drop percentage; the Penske lawsuit details (not needed).
- The live deleted page and the archive copy were not opened; the quotes rest on two outlets that reported them.
