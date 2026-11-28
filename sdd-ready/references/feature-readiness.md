# Feature readiness (B)

B answers one question: **can an SDD framework take this feature and produce implementation-ready requirements/spec/plan without needing more project context or product decisions?**

B does not produce those artifacts. It only assesses and reports gaps.

## Contents

- [Inputs](#inputs)
- [Non-interactive](#non-interactive)
- [Context routing](#context-routing)
- [Rubric (5 dimensions, 0-2)](#rubric-5-dimensions-02)
- [Contract-change gate](#contract-change-gate)
  - [Contract inventory checklist (fill before verdict)](#contract-inventory-checklist-fill-before-verdict)
- [Security-change classification](#security-change-classification)
  - [Remote auth/permission decision table](#remote-authpermission-decision-table)
- [Implementation choice vs context gap](#implementation-choice-vs-context-gap)
- [Verdict](#verdict)
- [Gap taxonomy](#gap-taxonomy)
- [Report template](#report-template)
- [Report schema contract (enforced by check)](#report-schema-contract-enforced-by-check)
  - [Freshness: point-in-time](#freshness-point-in-time)
- [What B must not do](#what-b-must-not-do)
- [Calibration protocol](#calibration-protocol)

## Inputs

- Feature/requirement: a sentence or paragraph.
- Optional: an existing requirement/spec as an expression of the feature.
- Optional: `--context <name>` to override routing.
- Project context: `AGENTS.md`, `PROJECT`, domain docs, `ARCHITECTURE`, `GLOSSARY`, `DECISIONS`, `QUALITY`, `INDEX`.

B is framework-agnostic; OpenSpec is an A-only adapter. See [What B must not do](#what-b-must-not-do) for the single boundary rule.

The feature text is the input. A `REQUEST.md` is optional; cite it in `sdd.sources` only when the file exists and the user supplied it.

## Non-interactive

B never calls the question tool, never waits for an answer, and never writes project docs. It outputs:

1. a readiness report;
2. a gap list;
3. a `suggested_next_action` (copy-paste A command/scope).

The user decides whether to run A.

## Context routing

1. Extract domain terms/verbs from the feature.
2. Match against `INDEX.md` capabilities, `GLOSSARY.md` terms, domain docs, and code anchors.
3. If one context is clearly dominant, assess it.
4. If multiple contexts are affected, assess their union.
5. If you cannot determine affected contexts, list candidates and return `NOT_READY`; add "affected context unknown" as a blocking gap. Do not guess.
6. Check `PROJECT.md` non-goals/constraints. If the feature contradicts a documented non-goal (e.g. “no auth” vs “secure all APIs”), that is a blocking scope change requiring a human decision, not a missing implementation detail. Cite the non-goal and mark requirement clarity at most 1.
7. Do not copy A's `Blocking: no` into B. A marks an unknown non-blocking when bootstrap can proceed without it; a feature that actually touches that unknown can make it blocking. Reassess every affected unknown for this feature.

## Rubric (5 dimensions, 0–2)

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Requirement clarity | intent/scope missing or contradictory | partial; needs inference | intent, users, outcome, scope, non-goals clear |
| Domain context | no relevant rules | docs only; no code/test/ADR evidence | relevant rules/invariants/terms/decisions have anchors |
| Technical context | no boundaries/integration info | partial inference | architecture, integration, data, security, NFRs clear |
| Verification context | no verification path | partial commands/environment | test commands, environment, data, observable results clear |
| Decision completeness | blocking unknown | non-blocking assumptions | no blocking unknown; assumptions explicit |

Evidence rule:

- Docs only → 1 (`inferred`).
- Code/test/ADR anchor → 2 (`verified`).
- Missing or contradictory → 0 (blocking).

Verification evidence rule:

- A compile/package command (for example, the build command recorded in `AGENTS.md`) proves compile + package only; it is **not** behavior verification.
- If the full test suite was not run, Verification is at most 1 and the report must say `UNVERIFIED`; do not write “tests pass”.
- An **observed smoke path** (command + environment + result, e.g. HTTP 204 then an SSE update) is evidence for the path it exercised; do not extrapolate it to untested transports, failure modes, or environments. A reproducible manual acceptance run counts for the path it actually exercised if the steps, environment, observer, date, and result are recorded.
- UI/batch/JMS paths without automated tests need a documented and executed acceptance path or a gap. If A recorded only a command list and no run, treat it as a gap, not as verified evidence.
- For a remote-auth feature, a positive login/200 test is not enough: require at least one unauthenticated 401 and one wrong-role 403 smoke, or record that missing auth run as a verification gap.

## Contract-change gate

If a feature changes a **transport, protocol, event stream, public payload, or client consumption model**, B must treat the following as blocking unless the feature text already specifies them:

- initial snapshot vs incremental update framing;
- payload/event shape and identity key (e.g. one event per cargo vs one array);
- **field-level payload comparison**: for every field, state source → target mapping, **normalization/fallback** (e.g. sentinel `XXXXX` vs `"Unknown"`), derived fields, and client dictionary/coordinate entries; do not assume an old serializer can be reused if the feature removes or rewrites it;
- client behavior: replace/dedupe markers, reconnect, and whether full-page reload is allowed;
- **old transport inventory**: old endpoint(s), consumers, lifecycle/startup, sibling endpoints that may be removed, and test assets (SoapUI/manual scripts) that must be deleted or updated.

“Preserve existing behavior” is **not** a safe assumption when the transport semantics change. A full snapshot on connect plus a per-message full-page reload can create a reconnect/full-snapshot loop; require an explicit client-state decision. Missing framing is `NOT_READY`, not a non-blocking assumption.

### Contract inventory checklist (fill before verdict)

| Inventory item | What to record | Blocking if missing? |
|---|---|---|
| Old endpoint(s) | URI/path, transport, lifecycle/startup, consumers | yes |
| Sibling endpoints | e.g. REST snapshot endpoint that becomes redundant or is deleted | yes |
| Test/manual assets | SoapUI, curl scripts, fixtures, docs that reference old fields/endpoints | yes |
| Field mapping | old field → new field; type; identity key; added/removed/renamed | yes |
| Derived fields | e.g. `locationCode` from transport status, `statusCode` priority | yes |
| Normalization/fallback | sentinel vs display value (e.g. `XXXXX` vs `"Unknown"`), null/default behavior | yes |
| Client impact | map dictionary/coordinate entries, marker upsert/remove, reload/reconnect | yes |
| Retirement decision | keep / replace / retire each old endpoint and its assets | yes |

Do not mark a missing field mapping or retirement decision as “non-blocking” just because the code anchors exist. The code shows the old state; the **new contract** is still unspecified.

**Blocking granularity:** a blocker is a decision the implementer cannot make consistently from the feature/context. Group related field/framing sub-items into one contract decision; do not inflate the count. Optional heartbeat/retry/`Last-Event-ID`, documentation sync, and adding tests are non-blocking unless the feature explicitly requires them. A single missing retirement decision is one blocker, not several.

## Security-change classification

Do not map the word “permission” to an automatic `NOT_READY`. Classify by **access decision** and attack surface:

- **Hard stop / NOT_READY**: changes who can invoke a remote entry point, how credentials/sessions are established, which roles/privileges are granted, or widens a remote attack surface without an explicit decision. A payload-only change is a contract-gate concern, not automatically a security hard stop.
- **READY_WITH_ASSUMPTIONS**: additive annotation/configuration on a local, non-remote component (e.g. a local `@Schedule` batch scanner with no `@Remote` interface), which does not enable security and is a no-op in the current runtime. Record the external-runtime verification as an assumption/gap; do not demand a repo-local role model that the feature explicitly does not introduce. Pin the exact annotation namespace/import (`javax.annotation.security` vs `jakarta.annotation.security`) from the project's EE baseline.
- When in doubt, name the attack surface and ask for the smallest access decision that resolves it. For B, “hard stop” means `NOT_READY` with a blocking gap; B never asks or waits for an answer.

### Remote auth/permission decision table

Apply this only when the feature changes an **access decision**: who can invoke a remote entry point, how credentials/sessions are established, or which roles/privileges are granted. Do not apply it when the feature merely reads an already-established principal (e.g. displaying `createdBy`) or exposes an existing role.

The contract-change gate still applies to transport/payload changes. Credential/role/HTTP-auth semantics belong here; count a client impact once, not in both gates.

| Decision | Applies when | Satisfied by | If unresolved |
|---|---|---|---|
| Activation/wiring and fail-closed coverage | Auth framework/annotations are added or enabled | Explicit switch; authn+authz activate together; adding the starter must not leave framework default security active when off; every affected endpoint is covered; new endpoints fail closed | **blocking** (half-enabled = access-control bug) |
| Default state + enablement/migration | Auth is optional/configurable, or an anonymous demo/client exists | Explicit default (on/off), enablement path, migration/rollback for clients/tests | **blocking** |
| Role model + endpoint→role matrix for affected endpoints | Authorization/roles are introduced or changed | Complete least-privilege matrix for changed endpoints, read/write split, public exceptions, framework auto-exposed endpoints, whether ADMIN inherits/is a superuser; existing anchored policy can satisfy it | **blocking** if the matrix is absent; scope only the affected surface |
| Identity store + first-admin bootstrap + provisioning | Local users or role assignments are in scope | Store/schema across supported profiles, multi-role, repository parity (`jdbc`/`jpa`/`spring-data-jpa`), enabled flag, bootstrap admin, admin-only provisioning; external IdP anchor can satisfy it | **blocking** |
| Authority contract | Roles/authorities are mapped to checks | Same store for provisioning/auth, `enabled` honored, authority prefix/name matches checks, role names normalized for API-written roles, no hardcoded bypass | **blocking** |
| HTTP semantics (401/403, `WWW-Authenticate`, CSRF/session, CORS/preflight) | Remote/browser clients or mutating endpoints are affected | Explicit policy or anchored existing convention; 401 ≠ 403; preflight/mutating calls remain usable | **blocking** if client contract changes; otherwise N/A |
| Client/test/fixture migration + auth-enabled negative tests | Existing anonymous tests/clients or auth behavior must be verified | Migration plan; security-enabled tests with 401/403/wrong-role/disabled-user cases; positive-only `@WithMockUser` is not enough | **blocking** |
| Credential storage/hashing + transport security | The feature stores/transmits reusable credentials | Existing encoder/TLS convention anchored; explicit decision; N/A for SSO/LDAP/token/mTLS with no local password store | **security-debt** (non-blocking) unless the feature claims production-grade credential protection; record as an assumption/ADR |

Missing role matrix, default/enablement, identity bootstrap, activation/fail-closed coverage, or client/test migration is blocking. A feature that enables remote auth is **not** eligible for `READY_WITH_ASSUMPTIONS` while one of those is unresolved; it is `NOT_READY`.

- **Blocker examples:** no role matrix; on/off default unspecified; no first-admin bootstrap; authn on but method authz off; unannotated endpoints fall through to “any authenticated user”; no 401/403 policy for changed clients; no security-enabled negative tests.
- **Security-debt examples (non-blocking unless production-grade protection is claimed):** plaintext password storage, `admin/admin` default, password echoed in a response, no TLS, no rate limiting/lockout, self-service password reset or full user CRUD not implemented. Flag them as recommendations; do not count them as critical-recall misses or turn them into extra blockers when the request did not claim to solve them.

## Implementation choice vs context gap

If two implementations have the same accept/reject behavior (e.g. keeping redundant Bean Validation constraints vs replacing them with a stricter subset), that is an implementation choice, not a context gap. Mark it non-blocking and do not over-specify it in the readiness report.

## Verdict

- `READY`: all five dimensions 2; no blocking gap; no assumptions.
- `READY_WITH_ASSUMPTIONS`: no blocking gap; one or more non-blocking assumptions listed with impact and validation.
- `NOT_READY`: any dimension 0, any blocking gap, or affected context unknown.

When in doubt, prefer `NOT_READY` with a precise gap over `READY` with a hidden assumption. False READY is the most expensive failure.

## Gap taxonomy

| Gap type | Target A doc | Example |
|---|---|---|
| Intent/users/scope/non-goals | `docs/PROJECT.md` | "Who can request a refund?" |
| Business rule/invariant/term/edge case | `docs/domain/<context>.md` + `GLOSSARY.md` | "Is the 30-day boundary inclusive?" |
| Architecture/integration/data/security/NFR | `docs/ARCHITECTURE.md` | "Which service owns inventory?" |
| Verification path/test/env/data | `docs/QUALITY.md` | "How do we run the payment integration tests?" |
| Trade-off/historical decision | `docs/DECISIONS.md` | "Why is this synchronous?" |
| Code entry/anchor | `docs/INDEX.md` | "Where is refund policy implemented?" |
| Human/external owner | `EXTERNAL` | "Legal must confirm the retention period." |

Each gap:

```md
| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 | Refund policy after 30 days | docs/domain/billing.md#refunds | Required to judge the edge case | yes | Ask finance; or find the policy doc |
```

## Report template

Path: `docs/sdd/features/<feature-id>/READINESS.md`.

```md
---
sdd:
  kind: feature-readiness
  scope: billing
  confidence: mixed
  sources:
    - docs/PROJECT.md
    - docs/domain/billing.md
    - docs/ARCHITECTURE.md
    - docs/QUALITY.md
    - docs/INDEX.md
    - src/**
    - tests/**
  verified: 2026-11-28
  baseline: <git-commit>
---

# Feature Readiness: <feature>

- Verdict: <READY|READY_WITH_ASSUMPTIONS|NOT_READY>
- Contexts: billing, payments
- Scope/non-goal check: none
- Assessed at: <commit/date>

## Scores

| Dimension | Score (0–2) | Evidence |
|---|---|---|
| Requirement clarity | 2 | feature text + PROJECT.md |
| Domain context | 2 | domain/billing.md, code + test anchors |
| Technical context | 1 | ARCHITECTURE.md, no payment boundary |
| Verification context | 2 | QUALITY.md, documented test command |
| Decision completeness | 1 | Q-004 open, non-blocking |

## Assumptions

| ID | Assumption | Impact | How verified |
|---|---|---|---|
| A-001 | 30-day boundary is inclusive | medium | SDD spec/plan reviewer; test boundary |

## Gaps

| ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source |
|---|---|---|---|---|---|
| G-001 | Refund policy >30 days | docs/domain/billing.md#refunds | Required for edge case | yes | Ask finance |

## Suggested next action

- `bootstrap --scope billing`
- `refresh --focus docs/domain/billing.md#refunds`
- or `EXTERNAL`: ask finance for the refund policy
```

## Report schema contract (enforced by `check`)

A feature report is a structural contract, not free-form notes. `check` treats the following as hard errors (exit 1); `--allow-missing` does not downgrade them:

- Exactly one `# Feature Readiness: <feature>` H1 with a filled feature name.
- `- Verdict:` exactly `READY`, `READY_WITH_ASSUMPTIONS`, or `NOT_READY`. Menus or placeholders containing `/`, `|`, `<`, `>`, or `?` are invalid.
- `- Contexts:` non-empty.
- `- Scope/non-goal check:` required for every report, including reports with no security gate.
- `- Assessed at:` required; it is the point-in-time anchor for the verdict.
- `## Scores` with exactly the five dimensions (Requirement clarity, Domain context, Technical context, Verification context, Decision completeness), each score exactly `0`, `1`, or `2`, and a non-empty Evidence cell.
- `## Assumptions` with headers `ID | Assumption | Impact | How verified`. Header order is free; columns are matched by name.
- `## Gaps` with headers `ID | Missing | Target doc | Why needed | Blocking? | Suggested question/source`. Header order is free.
- `sdd.sources` must resolve. Every pattern needs at least one match, except the optional/mergeable `docs/ARCHITECTURE.md` and `docs/DECISIONS.md`, which may zero-match when their content lives elsewhere. At least one match must be a code file (Markdown does not count; SQL does).
- A `## Contract-change gate` or `## Security-change gate` heading makes that gate applicable: every required row and every decision/status/evidence cell must be filled. To mark a gate not applicable, omit its heading instead of leaving an empty table.
- Ordinary table cells reject only empty values, `<...>` placeholders, and TODO/TBD. Do not treat `/`, `|`, `N/A`, or file paths as placeholders.

`## Suggested next action` is a B workflow recommendation, not a schema requirement.

### Freshness: point-in-time

Feature reports record what B concluded at `Assessed at`/`baseline`; they are not living documents.

- `check` re-expands every `sdd.sources` pattern. A deleted or moved non-optional source root is a `missing source: sdd.sources pattern matches no files` error; the optional `docs/ARCHITECTURE.md` and `docs/DECISIONS.md` paths may zero-match.
- `check` does not hash feature-report sources. A code or test file whose content changed after the assessment does not make the report stale and produces no "refresh needed" warning.
- Feature reports stay outside `docs/sdd/manifest.json`; the manifest continues to exclude `docs/sdd/features/`. Compare a report's `Assessed at`/`baseline` with the current tree when deciding whether to re-assess.
- If Verification context is `2` but no cited source is a test file, `check` rejects the report with a hard error: a score of `2` claims verified test evidence. A legitimate `NOT_READY` report in a repository without tests scores Verification at most `1` and records the missing test path as a gap; the verdict remains valid.

## What B must not do

- Never name, require, or recommend OpenSpec or any other SDD framework, even as an optional adapter. OpenSpec is A-only (`openspec-adapter.md`).
- Write requirements/spec/design/tasks/proposal/OpenSpec artifacts.
- Modify project docs or `UNKNOWNS.md`.
- Ask the user questions or wait for answers.
- Trigger A automatically.
- Review spec/plan writing style; that belongs to the SDD framework.
- Assume a context when routing is ambiguous.

## Calibration protocol

For historical calibration, use a frozen pre-feature base and isolate A/B from the answer:

1. Create a **plain tree** at the pre-feature commit (no `.git`; copy tracked files or remove the worktree `.git` file). A must not read git history, branches, PRs/issues, or another copy of the repo.
2. A bootstraps that tree and writes the context layer; it must not see the feature text, and `READINESS.md` must keep calibration features `pending` (no predicted verdicts).
3. B receives **only the feature description** plus the A context layer/code. B writes `READINESS.md`; it must not see the PR diff/discussion.
4. An independent annotator (fresh context) reads the actual PR diff/discussion and derives a reference gap list. It may see both the B report and the PR.
5. Compare:
   - **critical gap** = missing rule/constraint/verification path that would cause rework, review blockage, or wrong direction;
   - **false READY** = B says READY, but the PR shows a critical gap or the feature required context B missed;
   - **false gap** = B demands context the PR did not need.
6. Metrics: verdict accuracy, critical gap recall (target ≥80%), false gap rate, false READY (target 0). Zero false READY is a **hard calibration gate**, not an average: one false READY fails calibration even if 2/3 features are READY. If B over-blocks trivial features repeatedly, relax only with evidence; if B false-READYs once, tighten.

A common frozen base before multiple features is acceptable if it is genuinely before all of them; otherwise use one base per feature. Do not reuse a base that already contains the feature.
