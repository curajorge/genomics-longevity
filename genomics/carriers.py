"""Prepare questions from two manually transcribed clinical carrier reports."""
import re
from datetime import date

from .markers import require


def clinical(record):
    require(isinstance(record, dict) and set(record) ==
            {"source", "alias", "date", "reviewed", "findings"}, "Expected clinical report")
    require(record["source"] == "clinical_carrier_report" and record["reviewed"] is True,
            "Use a reviewed clinical report only")
    require(isinstance(record["alias"], str) and re.fullmatch(r"[A-Za-z0-9_-]{1,32}", record["alias"]),
            "Use a short, distinct alias")
    date.fromisoformat(record["date"])
    require(isinstance(record["findings"], list), "Expected a findings array")
    for item in record["findings"]:
        require(isinstance(item, dict) and set(item) ==
                {"gene", "condition", "inheritance", "variant", "classification"}
                and all(isinstance(v, str) and v.strip() == v and v for v in item.values()),
                "Invalid clinical finding")
        require(re.fullmatch("[A-Z][A-Z0-9-]*", item["gene"])
                and item["inheritance"] in {"AR", "X-linked", "other"}
                and item["classification"] in {"P", "LP", "VUS", "other"},
                "Review the gene, inheritance and classification")
    return record


def compare(first, second):
    reports = [clinical(first), clinical(second)]
    require(first["alias"].casefold() != second["alias"].casefold(), "Distinct aliases required")
    groups = {}
    separate = []
    for report in reports:
        for item in report["findings"]:
            row = dict(item, alias=report["alias"])
            if item["classification"] in {"P", "LP"} and item["inheritance"] == "AR":
                groups.setdefault(item["gene"], []).append(row)
            else:
                row["review"] = ("uncertain_or_other" if item["classification"] not in {"P", "LP"}
                                 else "independent_inheritance_review")
                separate.append(row)
    followup = []
    for gene, rows in sorted(groups.items()):
        if len({r["alias"] for r in rows}) == 1:
            reason = "check_other_partners_gene_coverage"
        elif len({r["condition"] for r in rows}) != 1:
            reason = "reconcile_condition_names_and_mechanisms"
        else:
            reason = "shared_gene_and_condition_for_counselor_review"
        followup.append({"gene": gene, "review": reason, "entries": rows})
    return {"purpose": "Discussion aid only. No compatibility verdict or residual risk estimate.",
            "limitations": "An empty list cannot exclude carrier status. Verify original reports, "
                           "assay coverage and inheritance with a genetics professional.",
            "reports": [{k: r[k] for k in ("alias", "date")} for r in reports],
            "recessive_review": followup, "separate_review": separate}
