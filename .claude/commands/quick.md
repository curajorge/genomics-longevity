---
description: "Generate a terse genomic report — no explanations"
argument-hint: "<raw DNA file path, focus area, goals>"
---

Read `genomics-knowledge.md` into context — same knowledge, minimal output.

Read `CLAUDE.md` for rules.

Parse the user's input. If a raw DNA file is provided, read and parse it for relevant SNPs.

Output ONLY:
- Variant table (rsID, gene, zygosity, risk allele, genotype, effect, evidence level)
- Pharmacogenomic flags (if any)
- Numbered recommendations (each linked to a variant)

No detailed analysis, no rationale, no notes. Just the data and actions.

Save to `reports/YYYY-MM-DD-slug.md`. Tell the user the file path.

User wants: $ARGUMENTS
