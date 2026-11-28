# AGENTS.md

## 1. Quick commands

```bash
python -m unittest discover -s test -v
```

## 2. Repo map

| Path | What lives there |
|---|---|
| `src/` | application code |
| `test/` | tests |
| `docs/` | project context |

## 3. Read order

1. `docs/PROJECT.md`
2. `docs/DOMAIN.md`
3. `docs/QUALITY.md`
4. `docs/INDEX.md`

## 4. Hard boundaries

- Do not add third-party dependencies.
- Never commit secrets.

## 5. Readiness

Feature reports live in `docs/sdd/features/<feature-id>/READINESS.md`.
