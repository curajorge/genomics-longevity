# Repository guide

Public software for private, local human genetics review. Use the [review skill](.agents/skills/genomics-review/SKILL.md) for record work. Keep personal inputs, derived reports, private paths, and screenshots outside this repository. Use synthetic data in tests and issues.

Run `python -m unittest discover -s tests -v` from the root. The CLI uses the Python standard library and must remain offline. Check explicitly selected files and the staged diff before publishing code. Never auto-stage a directory or publish a record.
