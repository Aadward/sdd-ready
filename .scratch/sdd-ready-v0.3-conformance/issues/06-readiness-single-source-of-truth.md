# 06: Readiness documentation single source of truth

**What to build:** The skill, references, templates, and checker agree on one value or rule for UNKNOWNS capacity, AUTONOMY ownership, B's OpenSpec boundary, REQUEST provenance, version references, and ARCHITECTURE/DECISIONS requirements for L3.

**Blocked by:** 03, 04, 05

**Status:** ready-for-agent

- [ ] UNKNOWNS capacity is one value (30 open / 160 lines) in the template, reference, checker, and changelog.
- [ ] AUTONOMY ownership is explicit: A may create one conservative `assumed` default at bootstrap; after human confirmation it is human-owned and A never edits it.
- [ ] B's OpenSpec boundary is one rule; contradictory permission to mention OpenSpec as optional is removed.
- [ ] REQUEST provenance is consistently optional or mandatory; no template cites a file that no workflow creates.
- [ ] All version references say 0.3.0.
- [ ] ARCHITECTURE and DECISIONS are either required for L3 or explicitly mergeable, consistently across the artifact specification and checker.
- [ ] A consistency test or lint fails on the known contradictory phrases.
