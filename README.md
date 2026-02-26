# Genomics & Longevity Analyst

A personal genomics analysis tool — knowledge base + Claude Code slash commands that read your raw DNA data, identify key variants, and generate actionable longevity reports backed by research.

No code, no dependencies. Just markdown files + Claude Code slash commands + git.

## How It Works

One file (`genomics-knowledge.md`) contains distilled genomics & longevity knowledge from sources like *Human Molecular Genetics* by Strachan & Read, *Outlive* by Peter Attia, and *Dirty Genes* by Ben Lynch, plus references to ClinVar, SNPedia, GWAS Catalog, and PharmGKB. When you run a command, Claude reads this file into context — it activates deep knowledge that produces research-grade output instead of generic health advice.

Reports are saved as `.md` files. You iterate on them in conversation. Git tracks everything.

## Commands

| Command | Example | What it does |
|---|---|---|
| `/analyze` | `/analyze my 23andMe raw data focusing on cardiovascular risk` | Full genomic report with variant tables, analysis, and recommendations. Saves to `reports/` |
| `/quick` | `/quick MTHFR and methylation status` | Terse report — variant table and actions, nothing else |
| `/adjust` | `/adjust add pharmacogenomics section for statins` | Edit the active report file in place |
| `/save-report` | `/save-report` | Mark report as final, git commit |
| `/find-report` | `/find-report APOE` | Search saved reports by gene, rsID, pathway, or keyword |
| `/save` | `/save` | Git add + commit + push everything |

## Typical Workflow

1. `/analyze raw-dna.txt focusing on longevity-associated variants and methylation pathway`
2. `/adjust also check APOE status and Alzheimer's risk`
3. `/adjust add pharmacogenomics for my current medications: metformin, atorvastatin`
4. `/save-report`

## Project Structure

```
genomics-longevity/
├── CLAUDE.md                        # Agent identity, rules, output format
├── genomics-knowledge.md            # The brain — 10 categories, 7+ books, 5 databases
├── README.md
├── .claude/
│   ├── settings.local.json          # Git command permissions
│   └── commands/
│       ├── analyze.md               # Full genomic report
│       ├── quick.md                 # Terse report
│       ├── adjust.md                # Modify active report
│       ├── find-report.md           # Search saved reports
│       ├── save-report.md           # Finalize + commit report
│       └── save.md                  # Quick git save
└── reports/                         # All generated reports (YYYY-MM-DD-slug.md)
```

## Knowledge Categories

The knowledge file covers:

1. Molecular Genetics Fundamentals
2. Epigenetics & Chromatin Biology
3. Telomere Biology & Cellular Aging
4. Nutrigenomics & Methylation
5. Longevity Medicine & Disease Prevention
6. Pharmacogenomics
7. Cardiovascular Genomics
8. Neurogenomics & Cognitive Longevity
9. Cancer Genomics & Risk Stratification
10. Immune System & Inflammation Genomics

Plus live research database references: SNPedia, ClinVar, dbSNP, GWAS Catalog, PubMed, PharmGKB.

## Setup

1. Clone this repo
2. Open the folder in Claude Code
3. Drop your raw DNA file in the project root
4. Run `/analyze my-raw-dna.txt focusing on longevity and methylation`
