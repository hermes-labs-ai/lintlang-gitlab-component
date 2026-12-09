"""Check actual reports from the two native component self-consumers."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for label in ("clean", "bad"):
    directory = ROOT / "reports" / label
    quality = json.loads((directory / "gl-code-quality-report.json").read_text())
    full = json.loads((directory / "lintlang-full.json").read_text())
    assert isinstance(quality, list), label + ": Code Quality is not an array"
    assert isinstance(full, list) and len(full) == 1, label + ": full report shape"
    report = full[0]
    expected_path = "tests/fixtures/" + label + ".yaml"
    assert report["file"] == expected_path, (label, report.get("file"))
    if label == "clean":
        assert report["verdict"] == "PASS", report
        assert quality == [], quality
        assert report["structural_findings"] == [], report
    else:
        assert report["verdict"] == "FAIL", report
        assert any(finding["code"] == "H1.1" for finding in report["structural_findings"])
        assert quality, "Bad fixture silently produced no Code Quality issues"
        for issue in quality:
            assert {"description", "check_name", "fingerprint", "severity", "location"} <= issue.keys()
            assert issue["location"]["path"] == expected_path, issue
            assert isinstance(issue["location"]["lines"]["begin"], int), issue
            assert issue["fingerprint"], issue
    print("PASS native artifacts:", label, report["verdict"], len(quality), "Code Quality issues")
