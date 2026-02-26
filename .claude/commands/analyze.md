---
description: "Generate a full genomic analysis report"
argument-hint: "<raw DNA file path, focus area, goals — be casual>"
---

Read `genomics-knowledge.md` into context first — it contains the book-sourced knowledge that makes your output excellent.

Then read `CLAUDE.md` for the report output format and rules.

Parse the user's input for:
- Path to raw DNA file (if provided — read and parse it for relevant SNPs)
- Focus area (full scan, specific pathway, specific gene)
- Goals (longevity optimization, disease risk, pharmacogenomics, methylation, etc.)
- Any known conditions or medications to flag

If a raw DNA file is provided:
1. Read the file and identify the format (23andMe, AncestryDNA, VCF, etc.)
2. Extract relevant SNPs based on the focus area
3. Cross-reference variants against the knowledge base
4. Look up rsIDs in context for known associations

Generate a full report following the format in CLAUDE.md. Include:
- Complete variant table with zygosity, risk alleles, and evidence levels
- Detailed analysis organized by biological pathway/system
- Pharmacogenomic flags for any drug-metabolism variants found
- Epigenetic considerations (especially MTHFR, methylation cycle variants)
- Actionable recommendations — each one linked to a specific variant
- Research links: SNPedia URLs (https://www.snpedia.com/index.php/RsXXXXXX), ClinVar, GWAS Catalog references

Save the report to `reports/YYYY-MM-DD-slug.md` where the slug describes the focus area.

Tell the user the file path. This is now the active report — future `/adjust` commands will update it.

User wants: $ARGUMENTS
