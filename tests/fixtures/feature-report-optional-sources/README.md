# Optional feature sources fixture

A repository whose optional `docs/ARCHITECTURE.md` and `docs/DECISIONS.md` are
merged elsewhere. A feature report may cite those paths and still pass; a
non-optional missing source remains a hard error. A legitimate `NOT_READY`
report scores Verification at 1 and cites no test source; the test-source hard
error only applies when Verification is 2.
