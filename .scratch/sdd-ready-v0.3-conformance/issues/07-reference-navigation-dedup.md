# 07: Reference navigation + dedup

**What to build:** Long references are navigable, the main skill tells the agent when to read each reference, and duplicated rules live in one authoritative place instead of being restated across the skill body and references.

**Blocked by:** 03, 06

**Status:** ready-for-agent

- [ ] Every reference longer than 100 lines has a table of contents.
- [ ] The main skill lists an explicit “read when” condition for each reference.
- [ ] Dimension definitions, question protocol, and hard rules have one authoritative source; the main skill links instead of restating them.
- [ ] A documentation lint or test fails when a required TOC or “read when” pointer is missing.
- [ ] The main skill stays within its 500-line / 5k-token budget.
