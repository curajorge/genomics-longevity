---
description: "Search saved genomic reports"
argument-hint: "<gene, rsID, pathway, keyword, or date>"
---

Search `reports/` directory:

1. Search filenames with Glob for matches
2. Search file contents with Grep for the query term (rsIDs, gene names, pathways, keywords)
3. If multiple matches, list them with: filename, title, date, focus area, key variants
4. If one match, show the full report
5. If no matches, say so and suggest what's available

User is looking for: $ARGUMENTS
