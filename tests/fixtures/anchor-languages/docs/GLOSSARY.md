---
sdd:
  kind: glossary
  scope: global
  confidence: mixed
  sources:
    - src/**
  verified: 2026-01-15
---

# Glossary

Code anchors in common non-Java languages must be recognized.

| Term | Definition | Code anchor |
|---|---|---|
| Python greeting | Rendered by the Python fixture. | `src/app.py#greeting` |
| Go entry | Go program entry point. | `src/main.go#main` |
| Package-relative Go service | Found below a source root. | `pkg/service.go#Serve` |
| Rust handler | Rust request handler. | `src/lib.rs#handle` |
| C# entry | C# program entry point. | `src/Program.cs#Main` |
| Ruby greeting | Ruby greeting method. | `src/app.rb#greet` |
| PHP greeting | PHP greeting function. | `src/index.php#greet` |
| JavaScript greeting | JavaScript greeting function. | `src/app.js#greet` |
| TypeScript greeting | TypeScript greeting function. | `src/app.ts#greet` |
| SQL table | SQL fixture table. | `src/schema.sql#users` |
| Missing Python | Deliberately missing anchor. | `src/missing.py#anything` |
| Missing Go | Deliberately missing anchor. | `src/missing.go#anything` |
| Missing Rust | Deliberately missing anchor. | `src/missing.rs#anything` |
| Missing C# | Deliberately missing anchor. | `src/missing.cs#anything` |
| Missing Ruby | Deliberately missing anchor. | `src/missing.rb#anything` |
| Missing PHP | Deliberately missing anchor. | `src/missing.php#anything` |
