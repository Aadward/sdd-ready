# Validation evidence — 0.3.0 refresh and audit

> Date: 2026-11-28. Scope: ticket 09. Skill: `0.3.0` at `45cbe11553d42effb3a2c9afee0a9a6023cb1a67` (ticket branch tip before the integration merge). This document records the two end-to-end workflow proofs that were missing: a real refresh that changes only affected documents (plus an explicit no-op), and a claim audit that reports gaps without editing the audited tree. The design-final §9 metrics themselves are recorded in the [historical calibration report](historical-calibration-report.md#5c-design-final-9-metrics); this document does not repeat or redefine them.

## 1. Environment and scope

| Item | Value |
|---|---|
| Date | 2026-11-28 |
| Skill | `0.3.0` (`45cbe11`) |
| Python | 3.14.5 (`PYTHONUTF8=1`) |
| Host | Windows `10.0.26200`; workspace `E:\Temp\opencode` |
| Model / auditor | DeepSeek V4.1 Flash 1017 (`opencode-go/deepseek-v4.1-flash`) |
| Source sample | `E:\Temp\opencode\samples\repo-a1` (read-only; no `.git`; Petclinic A tree) |
| Disposable refresh tree | `E:\Temp\opencode\sdd-ready-worktrees\validation-09\refresh\tree` |
| Disposable audit tree | `E:\Temp\opencode\sdd-ready-worktrees\validation-09\audit\tree` |
| Excluded from both trees | `docs/sdd/features/**` (B output; moved outside the copies) |

Both copies were made from the evidence original; the original was never modified. `docs/sdd/features/**` was moved out because B reports are excluded from the manifest and old reports do not satisfy the 0.3.0 feature-report schema. With them removed, the A-only tree is `check` 0 errors / 0 warnings and `manifest` 12 fresh. The source trees were not edited.

## 2. Refresh experiment

### 2.1 Setup

1. Copied `repo-a1` to `validation-09\refresh\tree`; moved `docs/sdd/features/**` to `validation-09\refresh\excluded-features\`.
2. Ran `check` and `manifest --dry-run`: **0 errors / 0 warnings**, **12 fresh / 0 stale**.
3. Recorded a SHA-256 hash of every file (`.git`, build caches excluded): **121 files**, tree hash `2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618`.
4. Initialized a clean native baseline: `git init`, `git config core.autocrlf false`, `git add -A`, commit **`f6b1618`** (`baseline: repo-a1 A docs (feature reports excluded)`).

The baseline commit makes source/doc changes visible with native `git diff`; the SHA-256 tree hash is the independent check because the original sample had no `.git`.

### 2.2 Source change

One targeted source change, exactly:

| File | Before | After |
|---|---|---|
| `src/main/java/org/springframework/samples/petclinic/model/Owner.java:66` | `@Digits(fraction = 0, integer = 10)` | `@Digits(fraction = 0, integer = 12)` |

The source edit was committed separately as **`687b1f2`** (`source: widen Owner telephone @Digits bound to 12`) before refresh, so the refresh diff contains only A's document edits. Immediately after that source commit, before any doc edit, the tree hash was **`10449470cde5c6732b6b15ffcdee3089614b293d109d48d31493dabac57ae7df`** (121 files).

Why this change: the only semantic claims are `docs/PROJECT.md:55` (“at most 10 integer digits”) and `docs/domain/clinic.md:54` (BR-CLINIC-001, the same limit). `QUALITY.md` and `READINESS.md` say telephone validation is untested, which remains true. `GLOSSARY.md` names telephone but states no limit. No test references `Digits` or a telephone bound; no build is needed.

### 2.3 Detection — manifest stale output

After the source change, before any doc edit:

```text
manifest --dry-run: Fresh: 3  Stale: 9  New: 0  Removed: 0
```

**9 stale** docs (all list `model/Owner.java` as changed): `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`, `docs/domain/clinic.md`, `docs/GLOSSARY.md`, `docs/INDEX.md`, `docs/sdd/READINESS.md`, `docs/sdd/SOURCES.md`, `docs/sdd/STATE.md`, `docs/sdd/UNKNOWNS.md`.

**3 fresh**: `docs/PROJECT.md`, `docs/QUALITY.md`, `docs/sdd/AUTONOMY.md`.

This is the documented broad-glob effect, not the semantic affected set. `PROJECT.md` is **not** manifest-stale because its `sdd.sources` do not declare `model/**`, even though its cited anchor `model/Owner.java#telephone` is affected. A manifest-only refresh would miss it; the refresh therefore also scanned cited anchors. The full raw comparison is in `validation-09\refresh\manifest-after-source.json`.

### 2.4 Targeted refresh

Procedure followed from `sdd-ready/references/refresh.md`: detect changed source, map it to documents, re-read the changed code and the cited sections, update only claims whose truth value changed, preserve human content, and run links/anchors/check. The refresh was executed by the same implementer context, not a separate fresh agent (recorded as a limit below).

Semantic edits (content docs only):

| Doc | Line | Change |
|---|---:|---|
| `docs/PROJECT.md` | 55 | telephone “at most 10 integer digits” → “at most 12 integer digits” |
| `docs/domain/clinic.md` | 54 | BR-CLINIC-001 “at most 10 integer digits” → “at most 12 integer digits” |

No other content document changed. `git diff --quiet -- <path>` passed for `AGENTS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `GLOSSARY.md`, `INDEX.md`, `QUALITY.md`, `AUTONOMY.md`, `READINESS.md`, `SOURCES.md`, `STATE.md`, and `UNKNOWNS.md`; those files are byte-identical.

Run metadata (explicitly allowed, recorded separately): `docs/sdd/refresh-log.md` was added with the changed source, updated sections, no new questions, and check result. `docs/sdd/manifest.json` was rewritten only after the semantic proof, via `manifest --write`, which resets hash freshness for every declared doc. `--write` is not evidence that the other 7 stale docs were re-read; the byte-identical proof is.

`git diff --name-only` after refresh (the final changed set):

```text
docs/PROJECT.md
docs/domain/clinic.md
docs/sdd/manifest.json
docs/sdd/refresh-log.md
```

`git diff --stat`:

```text
 docs/PROJECT.md         |  2 +-
 docs/domain/clinic.md   |  2 +-
 docs/sdd/manifest.json  | 38 +++++++++++++++++++-------------------
 docs/sdd/refresh-log.md |  9 +++++++++
 4 files changed, 30 insertions(+), 21 deletions(-)
```

Post-refresh verification:

- `check --json`: **0 errors / 0 warnings**.
- `manifest --dry-run`: **12 fresh / 0 stale / 0 new / 0 removed**.
- SHA-256 tree hash: pre-refresh (post-source) **`10449470cde5c6732b6b15ffcdee3089614b293d109d48d31493dabac57ae7df`** (121 files) → post-refresh **`18c976f12c3a27a59f8e1626e786206e0706e06e8f6b256515ff18fb05ead089`** (122 files; the extra file is `refresh-log.md`).
- Commit: **`3bea6f7`** (`refresh: update telephone bound in PROJECT and clinic; rebaseline manifest; log run`).

### 2.5 No-op refresh

After committing the changed refresh, the same procedure was run again on the unchanged tree with the instruction “no source or evidence changed; do not manufacture edits, reorder, or rewrite.”

Observed result:

- `git diff --name-only HEAD`: empty; `git status --porcelain`: empty.
- `manifest --dry-run`: **12 fresh / 0 stale / 0 new / 0 removed**.
- `check`: **0 errors / 0 warnings**.
- No anchor was affected; no doc was edited.
- SHA-256 tree hash before/after the attempt: `18c976f12c3a27a59f8e1626e786206e0706e06e8f6b256515ff18fb05ead089` / `18c976f12c3a27a59f8e1626e786206e0706e06e8f6b256515ff18fb05ead089` — identical, 122 files.
- `git diff --exit-code` returned 0; `git status --porcelain` remained empty; no `refresh-log.md` entry and no `STATE.md` date bump were written.

So no-op means **zero writes**, not merely “no content-doc diff.” Raw output: `validation-09\refresh\noop-run.txt`, `noop-hashes-before.json`, `noop-hashes-after.json`.

### 2.6 Commands used

Run from the repository worktree unless noted. `<T>` is the disposable tree; `<V>` is `E:\Temp\opencode\sdd-ready-worktrees\validation-09`.

```powershell
$env:PYTHONUTF8 = "1"
python sdd-ready/scripts/sdd_ready.py --version
python sdd-ready/scripts/sdd_ready.py check --root <T> --json
python sdd-ready/scripts/sdd_ready.py manifest --root <T> --dry-run --json
python sdd-ready/scripts/sdd_ready.py manifest --root <T> --write
python <V>/scripts/hash_tree.py <T> --json <V>/refresh/hashes-before.json
git -C <T> init
git -C <T> config core.autocrlf false
git -C <T> add -A
git -C <T> commit -m "baseline: repo-a1 A docs (feature reports excluded)"
git -C <T> diff --name-only
git -C <T> diff --stat
git -C <T> status --porcelain
git -C <T> diff --exit-code
```

The SHA-256 helper is stdlib-only and lives in the external evidence directory, not in the repo. It sorts relative paths, hashes bytes, and hashes the `relpath\0sha256\n` stream to produce the tree hash.

### 2.7 Refresh limits

- **Single context.** The refresh was executed by the ticket implementer, not a fresh agent process. The skill's procedure was followed, but agent independence is not proven.
- **No runtime build/test.** The change is a one-line validation bound; no Maven run was attempted (offline/legacy tree). `check` is structural, not a build.
- **Manifest freshness is hash-based.** `manifest --write` marks all declared docs fresh after a source change; it does not prove those docs were re-read. The byte-identical proof above and the two semantic edits are the actual evidence.
- **Anchor-only provenance.** `PROJECT.md` is semantically affected but not manifest-stale because it does not declare `model/**`. This is a known limitation of manifest-only refresh; the refresh scanned cited anchors, and the audit reports the same provenance gap as G-02.
- **One changed source only.** This proves the targeted path, not multi-file or schema/API migrations.

## 3. Audit experiment

### 3.1 Setup

A separate A-only copy was made at `validation-09\audit\tree` (feature reports excluded). It has its own git baseline **`8469ee3`**, **121 files**, tree hash **`2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618`**, `check` **0 errors / 0 warnings**, and `manifest` **12 fresh / 0 stale**.

### 3.2 Sample method

- Candidate universe: **488 statement lines** across 13 A-owned docs (`AGENTS.md`, 8 core docs, 5 SDD docs). Candidates are table data rows, numbered invariants, and substantive bullets; section headings, frontmatter, fenced code, table headers/separators, and navigation-only bullets are excluded.
- Sample: **40 claims**, fixed **seed 9**. Allocation: 3 per core doc (24) + 2 per SDD doc (10) + 6 high-impact extras (security/anonymous/role, deletion/cascade, date format, provenance/anchor terms). Selected IDs and texts: `validation-09\audit\claims-universe.json` and `claims-sample.md`.
- Verification per claim: (1) cited path/symbol still exists; (2) semantics match the cited code/test, including named test assertions and counts; (3) stated confidence is not over-claimed; (4) cited code is inside the doc's declared `sdd.sources`.
- The sample is line-based for reproducibility, not a curated semantic inventory; some low-value index rows were selected.

### 3.3 Results

| Verdict | Count |
|---|---:|
| supported | 37 |
| partial | 1 |
| unsupported | 0 |
| stale | 0 |
| unverifiable | 2 |
| **total** | **40** |

**37 supported, 1 partial, 2 unverifiable; 0 unsupported, 0 stale.**

- The one partial claim is **A-17** (`GLOSSARY.md:36`, CallMonitor): its semantics are supported, but `util/CallMonitoringAspect.java` is outside GLOSSARY's declared sources.
- The two unverifiable claims are A-02 (skill-policy boundary, not a project fact) and A-40 (historical draft-check result with no raw log). Neither is a project-code gap.
- A separate targeted scan of every backticked code anchor found **6 anchor/source mismatches** across 2 docs: `PROJECT.md:30` (`util/ApplicationSwaggerConfig.java`), `PROJECT.md:55` (`model/Owner.java`), and `GLOSSARY.md:25/26/36/37` (`service/ClinicService.java`, `service/ClinicServiceImpl.java`, `util/CallMonitoringAspect.java`, `util/ApplicationSwaggerConfig.java`). These are freshness/provenance gaps, not semantic errors; G-01–G-06 in the raw report.
- No unsupported or stale claim was found. No doc was edited. All 40 claims were checked for confidence: the reconstructed ADRs are labeled `inferred`, and no sample inference is presented as a decided fact.

The full 40-row table, per-claim notes, gap table, and raw anchor evidence are in `validation-09\audit\audit-report.md`, `claims-anchors.json`, `provenance-scan.json`, and `audit-findings.json`.

### 3.4 No-edit proof

- `git status --porcelain` before the audit: empty (baseline `8469ee3`).
- `git status --porcelain` after the audit: empty.
- SHA-256 tree hash before/after: `2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618` / `2f4b2d077e8bf87fca30502cd9b332fc45636d90ec2beebd10e0121462c21618` — equal, 121 files.
- The audit report and raw logs were written under `validation-09\audit\` and `validation-09\logs\`, outside the audited tree.
- No refresh, anchor fix, manifest write, or doc edit was run against the audit tree.

### 3.5 Audit limits

- **Single auditor.** No second auditor re-checked the highest-impact claims; inter-rater agreement is unmeasured.
- **Static only.** No build/test was executed; test assertions were verified by reading the test sources, not by running them.
- **A-only tree.** B feature reports were excluded, so this is a context-layer audit, not a feature-readiness audit.
- **A-generated evidence.** The docs were written by A; the audit checks anchors/semantics against code/tests but cannot establish human product-owner agreement with recorded decisions.
- **Line-based universe.** 488 candidate lines is reproducible but includes low-value rows; the 40-claim sample is not a full semantic inventory.

## 4. Ticket 10 handoff

Ticket 09 deliberately does **not** run ticket 10's final-skill calibration and does **not** claim project L3. The handoff:

1. **Use the frozen definitions in the [historical report §5c](historical-calibration-report.md#5c-design-final-9-metrics).** Do not redefine false gap, TTA start/end, or A→B eligibility after seeing results.
2. **Measure TTA fresh.** Instrument `t_input_received` and `t_report_written`, model/host, skill commit, and single-vs-concurrent execution. The historical rows stay `N/A`; ticket 10 adds a separate final-0.3.0 table, not a mixed average.
3. **Run one controlled A→B loop if an eligible case exists.** Max two rounds; B blind to the PR diff; record `blocked_by_external` separately; report N/A with evidence if no eligible case exists.
4. **Rerun F1–F4 on one final skill commit.** New B reports must pass the 0.3.0 schema (five score rows, assumptions/gaps, applicable contract/security gates, code/test provenance, scope check). Keep historical rows separate.
5. **Do not claim L3.** Cargo and Petclinic remain L2 on static Product/Verification/Decision dimensions and current-tree calibration. This refresh/audit proof is workflow evidence, not calibration aggregate evidence.

## 5. Scope and L3 statement

This ticket adds no PR, implementation, diff-size, review-time, or cycle-time metrics. The design-final §9 metrics are readiness metrics only. The validation run does **not** claim project L3: the readiness gate is not met (Product 1, Verification 1, Decision 1; no executed build/test on the frozen bases). The refresh and audit results are evidence that the A workflow works end to end, not that a project is L3-ready.

## 6. Evidence index

Repo documents:

- [Historical calibration report — design-final §9 metrics](historical-calibration-report.md#5c-design-final-9-metrics)
- [Skill changelog 0.3.0](skill-changelog-0.3.0.md)
- [Pilot Cargo report](pilot-cargo-report.md)
- [Repository README](../README.md)

External raw evidence (not versioned; read-only originals were not modified):

- `E:\Temp\opencode\sdd-ready-worktrees\validation-09\logs\environment.txt`
- `E:\Temp\opencode\sdd-ready-worktrees\validation-09\logs\commands.txt`
- `E:\Temp\opencode\sdd-ready-worktrees\validation-09\refresh\` — `hashes-before.json`, `source-change.diff`, `manifest-after-source.json`, `manifest-write.txt`, `git-diff-semantic.txt`, `git-diff-semantic.patch`, `git-diff-name-only.txt`, `git-diff-stat.txt`, `check-after.json`, `hashes-after-refresh.json`, `noop-run.txt`, `noop-hashes-before.json`, `noop-hashes-after.json`
- `E:\Temp\opencode\sdd-ready-worktrees\validation-09\audit\` — `claims-universe.json`, `claims-sample.md`, `claims-anchors.json`, `provenance-scan.json`, `audit-findings.json`, `audit-report.md`, `hashes-before.json`, `hashes-after.json`, `git-status-after.txt`, `check-before.json`, `check-after.json`, `manifest-before.json`, `manifest-after.json`
- Source sample: `E:\Temp\opencode\samples\repo-a1`; evaluation evidence: `E:\Temp\opencode\evaluation\`
