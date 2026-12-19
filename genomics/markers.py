"""Stream a single MyHeritage export against explicitly curated markers."""
import csv
import re
from collections import Counter
from datetime import datetime
from urllib.parse import urlparse


def require(condition, message):
    if not condition:
        raise ValueError(message)


def manifest(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = "rsid chromosome position alleles effect source reviewed".split()
    require(reader.fieldnames == fields, "Unexpected marker manifest header")
    markers = {}
    for m in reader:
        require(set(m) == set(fields) and all(m.values()), "Incomplete marker row")
        key = m["rsid"]
        require(re.fullmatch(r"rs[1-9]\d*", key) and key not in markers,
                "Invalid or repeated marker ID")
        require(m["chromosome"] in {str(i) for i in range(1, 23)}
                and re.fullmatch(r"[1-9]\d*", m["position"]), "Invalid autosomal locus")
        require(re.fullmatch("[ACGT]{2}", m["alleles"]) and len(set(m["alleles"])) == 2
                and m["effect"] in set(m["alleles"]), "Invalid alleles")
        url = urlparse(m["source"])
        require(url.scheme == "https" and url.hostname, "Missing evidence URL")
        datetime.strptime(m["reviewed"], "%Y-%m-%d")
        markers[key] = m
    require(markers, "Empty manifest")
    return markers


def header(stream, expected_time):
    meta = {}
    strand = []
    for line in stream:
        if line.startswith("##"):
            key, sep, value = line[2:].strip().partition("=")
            require(sep and key not in meta, "Malformed or duplicate metadata")
            meta[key] = value
        elif line.startswith("#"):
            if "strand" in line.lower():
                strand.append(line.strip())
        else:
            require(line.strip() == "RSID,CHROMOSOME,POSITION,RESULT", "Unexpected columns")
            break
    else:
        raise ValueError("Missing CSV header")
    require(meta.get("fileformat") == "MyHeritage" and meta.get("format") == "MHv1.0"
            and meta.get("reference") == "build37", "Unsupported export or genome build")
    require(strand == ["# The genotype is reported on the forward (+) strand with respect to the human reference build 37."],
            "Unknown or conflicting strand")
    require(meta.get("timestamp") == expected_time, "Export timestamp mismatch")
    datetime.strptime(expected_time, "%Y-%m-%d %H:%M:%S UTC")
    return {"format": "MHv1.0", "build": "GRCh37", "strand": "+", "timestamp": expected_time}


def classify(marker, row):
    _, chrom, pos, gt = row
    if (chrom, pos) != (marker["chromosome"], marker["position"]):
        return {"status": "locus_mismatch"}
    if gt in {"", "--", "00", "NN", "./."}:
        return {"status": "no_call"}
    if len(gt) != 2 or not set(gt) <= set(marker["alleles"]):
        return {"status": "unexpected_alleles"}
    return {"status": "called", "genotype": gt, "effect_copies": gt.count(marker["effect"])}


def audit(stream, markers, expected_time):
    meta = header(stream, expected_time)
    calls = {}
    total = 0
    for row in csv.reader(stream, strict=True):
        require(len(row) == 4 and all(row[:3]), "Malformed export row")
        total += 1
        key = row[0]
        if key in markers:
            calls[key] = ({"status": "duplicate"} if key in calls
                          else classify(markers[key], row))
    require(total, "Empty export")
    results = [dict(m, **calls.get(k, {"status": "absent"})) for k, m in markers.items()]
    return {"purpose": "Research-only transcription audit. No carrier or disease inference.",
            "export": meta, "rows_read": total, "requested": len(results),
            "coverage": dict(Counter(r["status"] for r in results)), "markers": results}
