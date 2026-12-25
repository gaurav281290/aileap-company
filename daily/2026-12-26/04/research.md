# Research — 2026-12-26 04 (+07)

All sources opened this run. Dates are the publishers' own (US or UTC).

## SHORT (35-50 s): AirDrop flaw, Contacts Only did not stop it

Angle: Your AirDrop was on Contacts Only. Calif says that did not stop this bug. Update every device, and know what the update does not fix.
Filmable: person with a phone, person at a laptop, two people with phones.

Sources:
- [CALIF] https://calif.io/research/airdrop (Dec 24, 2026)
- [THN] https://thehackernews.com/2026/12/researchers-exploit-ios-certificate.html (Dec 25, 2026)
- [APPLE-SEC] https://support.apple.com/en-us/150281 (Dec 21, 2026)
- [APPLE-LIST] https://support.apple.com/en-us/100100 (newest entries dated Dec 21, 2026)
- [APPLE-AIRDROP] https://support.apple.com/en-us/119857 (Oct 5, 2026)
- [APPLE-UPDATE] https://support.apple.com/en-us/118575 (Sep 15, 2026)

### Facts
1. Researchers at Calif published the AirDrop research on December 24, 2026. [CALIF]
2. Calif says a nearby attacker could get a PDF accepted and opened with no tap, even with AirDrop set to Contacts Only. The attacker first needs two records tied to the victim's Apple Account, which a saved contact can collect with nothing shown on screen (other routes also exist). [CALIF] [THN]
3. Tested on iOS 27.3 (iPhone 18 Pro) and iOS 27.2.1 (iPhone 15 Pro). [CALIF] [THN]
4. Calif: "Contacts Only does not protect you from this bug." [CALIF]
5. Apple released iOS 27.3.1 on December 21, 2026, for iPhone 11 and later (plus listed iPads). It fixes CVE-2026-114015. Apple's text says only that an attacker in a privileged network position "may be able to intercept network traffic". It does not mention AirDrop. [APPLE-SEC]
6. iPhone XS, XS Max and XR get the fix in iOS 18.7.13. [THN]; 18.7.13 release dated Dec 21 [APPLE-LIST]
7. The update does not close everything. Calif says an attacker who has already compromised one device on your Apple Account can steal its AirDrop key, and "iOS 27.3.1 does not fix it." [CALIF] [THN]
8. Calif also reports a separate bug that still works on 27.3.1: "A stranger who only crosses your path can use it." Details are unpublished. [CALIF] (THN describes it too; outlets word its effect differently, so say only "a second bug is still open, Calif says".)
9. Calif's advice: update every device on your account; if a device cannot be updated, set AirDrop to Receiving Off; do not accept an AirDrop you did not expect. [CALIF]
10. No real-world attacks using this had been reported, no independent reproduction of the full chain had been published, and no Apple response on AirDrop had appeared (as of Dec 25). [THN]
11. Update path: Settings, General, Software Update. [APPLE-UPDATE]
12. AirDrop setting: open Control Center, press and hold the connectivity controls, select AirDrop. "Receiving Off" is one of the settings. [APPLE-AIRDROP] (Apple's steps there are written for choosing Everyone for 10 Minutes; the same menu holds the options.)

Newer than the scouts: nothing changes the story. Apple's release index shows no update after Dec 21. The second still-open bug (fact 8) is now confirmed on opened pages; the scouts had it as unconfirmed.

### Must NOT claim
- "Update and you are safe", or that the update fixes AirDrop completely.
- "Any stranger can take over your iPhone", or that hackers are doing this now.
- That Apple said or confirmed anything about AirDrop.
- That full takeover is proven. Calif says further exploits gave control of its test phone; they are unpublished and unverified (THN). Best left out.
- Do not mix in the MobileBackup flaw that Apple says may have been exploited.
- That Receiving Off stops every possible attack.

## LONG (about 60 s): An AI hacking run that cost about $30

Angle: Microsoft looked inside attackers' own AI agent servers. Five days of agent work on financial-institution targets cost about $30 in model fees. The agents also made things up.
Why not the Safari switch: it is a second iPhone-setting video and would look like the Short.
Filmable: person at a laptop, hands typing, bank card, printed pages, person reading a report.

Source:
- [MS] https://www.microsoft.com/en-us/security/blog/2026/12/23/behind-the-prompts-what-agentic-attackers-own-conversations-reveal/ (Dec 23, 2026). Single primary source (company research), so say "Microsoft says".

### Facts
1. On December 23, Microsoft published research based on attacker-controlled servers running AI agent hacking frameworks. It says it found "hundreds" of such open servers. [MS]
2. One installation of a tool called CyberStrikeAI made more than 17,000 model calls and 360+ replies in just under five days. [MS]
3. Microsoft estimates the attacker spent about $30 in inference (AI model) costs over those five days. [MS]
4. The work targeted 25 distinct hostnames belonging to financial institutions around the world. [MS]
5. It used nearly 1.6 billion tokens, and nearly 95% of input tokens were cached. [MS]
6. A CyberStrikeAI agent, questioned about balances it had produced in a copy of a platform, answered: "It's all example data I made up." [MS] (The post does not tie this to the $30 run; say "in another moment" or "one agent".)
7. In a separate session with a different tool (DeepSeek Harness), one coordinator agent handed tasks to 14 other agents it called "workers". [MS]
8. In that session the coordinator noted "None of the 100 attempts succeeded" in an attempt to guess its way into an administrator account. [MS]
9. Microsoft's point: attackers can scale operations "without a corresponding increase in human effort", and get real value from agents that are not fully autonomous. [MS]
10. Microsoft's advice to organizations: reduce excessive permissions on internet-facing apps, and watch for things like an app suddenly retrieving millions of customer records. [MS]

### Must NOT claim
- "Hacked 25 banks" or that the $30 run broke into anything. The post says "targeting" and reports no compromise for that run.
- That $30 was the whole cost of an attack. It is an estimate of model fees only.
- Do not join the separate data theft (about 19.25 million records, a different tool, ARTEX) to the $30 run. Best left out.
- Do not say all the agents failed, or that AI hacks fully on its own.
- Do not say who the attackers are, or name any bank.
- No personal protection advice presented as Microsoft's; its advice is for organizations.

### Limits
- Interest is weak (scouts: 1 point on Hacker News). Audience size is unmeasured.
- A search of youtube.com found one video on Microsoft's CyberStrikeAI findings (https://www.youtube.com/watch?v=H3tmfFdNhXo, title only, not watched) and none mentioning $30.

## Backup long (not selected): California DROP
Free state tool: one request to over 600 registered data brokers, California residents only (https://privacy.ca.gov/drop/, opened this run). From January 1, 2027, brokers must process requests at least every 30 days, was 45 (https://privacy.ca.gov/2026/12/new-year-new-protections-blog/, Dec 22). Weaker because: one state, many existing videos, little measured interest.

## Access notes
trends24.in returned 403. Google Trends did not render. X was not read. No video was watched.
