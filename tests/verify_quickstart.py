"""Exercise the scanner override in the README with the actual component script."""

import json
import os
import subprocess
import tempfile
from importlib.metadata import version
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
source = json.loads((ROOT / "SOURCE").read_text())
readme = (ROOT / "README.md").read_text()
example = readme.split("```yaml\n", 1)[1].split("```", 1)[0]
(include,) = yaml.safe_load(example)["include"]
assert include["component"] == (
    "gitlab.com/rbosch1/lintlang-ci/code-quality@" + source["component_version"]
)
inputs = include["inputs"]
assert inputs == {
    "path": "AGENTS.md",
    "fail-on": "fail",
    "lintlang-version": "1.0.1",
}
installed = version("lintlang")
assert installed == inputs["lintlang-version"]
assert subprocess.check_output(["lintlang", "--version"], text=True).strip() == (
    f"lintlang {installed}"
)
spec, jobs = yaml.safe_load_all((ROOT / "templates/code-quality.yml").read_text())
assert (
    spec["spec"]["inputs"]["lintlang-version"]["default"]
    == source["default_lintlang_version"]
)
(script,) = jobs["$[[ inputs.job-name ]]"]["script"]
script = script.replace("$[[ inputs.fail-on ]]", inputs["fail-on"])

for retry, expected in [
    ("Retry until success.", "FAIL"),
    ("Retry at most twice, then report the error.", "PASS"),
]:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        path = inputs["path"]
        (root / path).write_text("## If the service times out\n" + retry + "\n")
        result = subprocess.run(
            ["sh", "-ec", script],
            cwd=root,
            env=dict(os.environ, LINTLANG_SCAN_PATH=path, LINTLANG_SCAN_BASELINE=""),
            timeout=60,
        )
        assert result.returncode == (1 if expected == "FAIL" else 0)
        (report,) = json.loads((root / "lintlang-full.json").read_text())
        quality = json.loads((root / "gl-code-quality-report.json").read_text())
        assert report["file"] == path and report["verdict"] == expected, report
        if expected == "FAIL":
            (issue,) = quality
            assert issue["check_name"] == "H2" and issue["severity"] == "blocker"
            assert issue["location"] == {"path": path, "lines": {"begin": 2}}, issue
            assert [f["code"] for f in report["structural_findings"]] == ["H2"]
        else:
            assert not report["structural_findings"] and quality == []
        print("PASS quickstart:", expected, retry)
