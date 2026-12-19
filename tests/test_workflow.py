import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from genomics.__main__ import main, private_path, read_report, save, ROOT
from genomics.carriers import compare
from genomics.markers import audit, manifest

TIME = "2001-01-01 00:00:00 UTC"
HEADER = f"""##fileformat=MyHeritage
##format=MHv1.0
##timestamp={TIME}
##reference=build37
# The genotype is reported on the forward (+) strand with respect to the human reference build 37.
RSID,CHROMOSOME,POSITION,RESULT
"""
PANEL = """rsid,chromosome,position,alleles,effect,source,reviewed
rs1,1,100,CG,C,https://example.org/study,2001-01-01
rs2,2,200,AG,A,https://example.org/study,2001-01-01
"""


def run(rows, header=HEADER):
    return audit(io.StringIO(header + rows), manifest(io.StringIO(PANEL)), TIME)


def report(alias, *items):
    return dict(alias=alias, source="clinical_carrier_report", reviewed=True,
                date="2001-01-01", findings=list(items))


def finding(variant="v1", mode="AR", status="P", condition="Example"):
    return dict(gene="DEMO", condition=condition, variant=variant,
                inheritance=mode, classification=status)


class Markers(unittest.TestCase):
    def test_effect_direction_and_missing(self):
        for gt, n in [("GG", 0), ("CG", 1), ("GC", 1), ("CC", 2)]:
            result = run(f'"rs1","1","100","{gt}"\n')
            self.assertEqual(result["coverage"], {"called": 1, "absent": 1})
            self.assertEqual(result["markers"][0]["effect_copies"], n)
            self.assertNotIn("effect_copies", result["markers"][1])

    def test_ambiguous_rows_never_counted(self):
        for row, status in [("1,100,--", "no_call"), ("1,100,", "no_call"),
                            ("2,100,GG", "locus_mismatch"), ("1,101,GG", "locus_mismatch"),
                            ("1,100,AG", "unexpected_alleles"),
                            ("1,100,GG\nrs1,1,100,CC", "duplicate")]:
            call = run("rs1," + row)["markers"][0]
            self.assertEqual(call["status"], status)
            self.assertNotIn("effect_copies", call)

    def test_reject_wrong_export(self):
        for old, new in [("37", "38"), ("forward", "reverse"), (TIME, "other"),
                         ("MHv1.0", "MHv2"), ("RESULT", "score"), ("MyHeritage", "other")]:
            with self.assertRaises(ValueError):
                run("rs1,1,100,CC", HEADER.replace(old, new))

    def test_reject_incomplete_data(self):
        for rows in ("", "rs1,1,100", "rs1,1,100,CC,0"):
            with self.assertRaises(ValueError):
                run(rows)

    def test_reject_bad_evidence(self):
        for panel in (PANEL.replace("rs1", "rs2"), PANEL.replace("CG,C", "CG,A"),
                      PANEL.replace("https:", "file:"), PANEL.replace("CG", "CC")):
            with self.assertRaises(ValueError):
                manifest(io.StringIO(panel))


class CarrierReview(unittest.TestCase):
    def test_different_variants_same_gene(self):
        result = compare(report("a", finding()), report("b", finding("v2", status="LP")))
        self.assertEqual(result["recessive_review"][0]["review"],
                         "shared_gene_and_condition_for_counselor_review")

    def test_condition_mismatch(self):
        result = compare(report("a", finding()), report("b", finding(condition="Other")))
        self.assertIn("reconcile", result["recessive_review"][0]["review"])

    def test_separate_x_and_vus(self):
        result = compare(report("a", finding(), finding(mode="X-linked")),
                         report("b", finding(status="VUS")))
        self.assertIn("coverage", result["recessive_review"][0]["review"])
        self.assertEqual(len(result["separate_review"]), 2)

    def test_empty_does_not_clear(self):
        result = compare(report("a"), report("b"))
        self.assertIn("cannot exclude", result["limitations"])
        self.assertNotIn("risk", result)

    def test_source_and_identity(self):
        for b in [report("A"), dict(report("b"), reviewed=False),
                  dict(report("b"), source="consumer"), run("rs1,1,100,CC")]:
            with self.assertRaises(ValueError):
                compare(report("a"), b)


class Privacy(unittest.TestCase):
    def test_repo_paths(self):
        with self.assertRaises(ValueError):
            private_path(ROOT / "tests" / ".." / "private.json")

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "result.json"
            save(p, {"initial": True})
            with self.assertRaises(FileExistsError):
                save(p, {})
            self.assertTrue(read_report(p)["initial"])

    def test_duplicate_key(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "result.json"
            p.write_text('{"alias":"x","alias":"y"}', encoding="utf8")
            with self.assertRaises(ValueError):
                read_report(p)

    def test_cli_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp)
            (p / "in.csv").write_text(HEADER + "rs1,1,100,CG\n", encoding="utf8")
            (p / "panel.csv").write_text(PANEL, encoding="utf8")
            args = ["audit", "--expected-time", TIME, "--export", str(p / "in.csv"),
                    "--manifest", str(p / "panel.csv"), "--out", str(p / "audit.json")]
            logs = io.StringIO()
            with redirect_stdout(logs), redirect_stderr(logs):
                with self.assertRaises(SystemExit):
                    main(args)
                main(args + ["--confirmed-identity"])
                for alias in ("a", "b"):
                    save(p / (alias + ".json"), report(alias, finding()))
                main(["compare", "--first", str(p / "a.json"), "--second", str(p / "b.json"),
                      "--out", str(p / "review.json"), "--confirmed-identity"])
            self.assertEqual(read_report(p / "audit.json")["coverage"]["called"], 1)
            self.assertTrue(read_report(p / "review.json")["recessive_review"])
            self.assertNotIn(str(p), logs.getvalue())
            self.assertNotIn("DEMO", logs.getvalue())
            self.assertNotIn("CG", logs.getvalue())


if __name__ == "__main__":
    unittest.main()
