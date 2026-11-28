---
sdd:
  kind: project
  scope: global
  confidence: decided
  sources:
    - README.md
    - src/**
  verified: 2026-01-15
---

# Project

## What it is

A tiny Python greetings service used by the CLI fixture harness.

## Users and jobs

| Role | Job to be done |
|---|---|
| Maintainer | Verify readiness documentation checks. |

## Goals

- Keep the fixture small and deterministic.

## Non-goals

- No network access and no third-party packages.

## Success and failure

- Success: `check` reports no errors or warnings.
- Failure: stale evidence or missing context docs go unnoticed.
