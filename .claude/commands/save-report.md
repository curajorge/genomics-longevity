---
description: "Finalize and commit the active report to git"
---

Find the most recently modified `.md` file in `reports/`. That's the active report.

Read it. Update its **Status** from `Draft` to `Final`.

Then:
1. `git add` the report file
2. `git commit` with message format: `"report: slug-name"` (e.g., `"report: apoe-alzheimers-risk-analysis"`)
3. `git push`

Confirm to the user: file path, report name, commit done.
