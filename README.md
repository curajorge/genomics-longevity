# Genomics & Longevity

A local review workflow for human genetics. Audit selected MyHeritage calls against a curated list, organize private profiles and lab trends, or prepare questions from **clinical** carrier reports. No network access, external packages or automated publication in the CLI.

## Start here

Run from the repository root with Python 3.9 or later. Use a supported Python release for real records. Store all health files in a private directory **outside this checkout**, with restricted permissions. The tools refuse to overwrite a result. Outputs contain sensitive information. File permissions on Windows depend on the parent directory.

```sh
python -m unittest discover -s tests -v
python -m genomics --help
```

Codex can discover [genomics-review](.agents/skills/genomics-review/SKILL.md). Claude commands use the same instructions. The [profile outline](.agents/skills/genomics-review/references/profile-template.md) separates measurement history, research associations, clinical findings and corrections. The original [knowledge outline](genomics-knowledge.md) is a historical topic list, not a curated allele database.

## Research audit

Use an unmodified, forward-strand MyHeritage MHv1.0 CSV with build 37 and the standard English strand comment. Check the owner in the source account and compare the UTC timestamp with an independent record. The confirmation flag records your assertion. Software cannot identify the person from these headers.

Prepare a private UTF-8 CSV with unique rsIDs and reviewed, biallelic autosomal SNVs on the same build and strand. The following example is fabricated to show the schema. Never use its coordinates or effect allele for research.

```csv
rsid,chromosome,position,alleles,effect,source,reviewed
rs1,1,100,CG,C,https://example.org/study,2001-01-01
```

```sh
python -m genomics audit --export ../private/export.csv --manifest ../private/panel.csv --expected-time "2001-01-01 00:00:00 UTC" --confirmed-identity --out ../private/audit.json
```

Replace the example timestamp and paths. The command streams the export and returns counts and evidence metadata for requested markers. Only exact locus and valid allele matches receive a copy count. Duplicate, no-call, locus mismatch, unexpected allele and absent states remain distinct. A count describes the supplied allele, not a diagnosis or a risk estimate. The software does not fetch or validate the study, harmonize orientations, infer missing calls, perform liftover or estimate polygenic risk. Follow the [evidence guide](.agents/skills/genomics-review/references/profile.md).

## Clinical carrier review

Use two independently identified clinical carrier reports. Transcribe the relevant findings into separate private JSON files and verify them. Keep the original reports for panel coverage, limitations and follow-up. This example uses invented data.

```json
{
  "alias": "partner-a",
  "date": "2001-01-01",
  "source": "clinical_carrier_report",
  "reviewed": true,
  "findings": [
    {"gene": "DEMO", "condition": "Example", "inheritance": "AR",
     "variant": "v1", "classification": "LP"}
  ]
}
```

Use distinct aliases. Inheritance accepts `AR`, `X-linked` or `other`. Classification accepts `P` (pathogenic), `LP` (likely pathogenic), `VUS` (uncertain significance) or `other`. Copy the lab classification. An empty array means no entries were transcribed. It does not encode a negative screen.

```sh
python -m genomics compare --first ../private/a.json --second ../private/b.json --confirmed-identity --out ../private/questions.json
```

The command groups AR P/LP findings by gene, flags condition differences and prompts a coverage check for one-sided entries. It keeps other inheritance modes and uncertain findings separate. It relies on your transcription and cannot authenticate a report, infer missing coverage, determine fertility or clear a couple. Review the [clinical guide](.agents/skills/genomics-review/references/carriers.md) with the source reports and a genetics professional.

## Privacy

Use synthetic examples for tests. Git ignore rules are only a backup. Review the exact diff before publication. Keep clinical information, raw exports, private reports and personal file paths out of commits, issue comments and CI logs. Private review commands do not select reports by recency or push them to Git.
