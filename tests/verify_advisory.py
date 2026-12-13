"""Exercise the shipped advisory script when one file in a directory is invalid."""

import json
import os
import subprocess
import tempfile
from importlib.metadata import version
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
spec, jobs = yaml.safe_load_all((ROOT / "templates/code-quality.yml").read_text())
default = spec["spec"]["inputs"]["lintlang-version"]["default"]
assert (
    version("lintlang")
    == default
    == json.loads((ROOT / "SOURCE").read_text())["default_lintlang_version"]
)
(script,) = jobs["$[[ inputs.job-name ]]"]["script"]
script = script.replace("$[[ inputs.fail-on ]]", "none")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    inputs = root / "mixed inputs"
    inputs.mkdir()
    (inputs / "AGENTS.md").write_text(
        "# Instructions\nRetry the build at most twice.\n"
    )
    broken = inputs / "broken.py"
    broken.write_text("def invalid(:\n")
    result = subprocess.run(
        ["sh", "-ec", script],
        cwd=root,
        check=False,
        env=dict(os.environ, LINTLANG_SCAN_PATH=inputs.name, LINTLANG_SCAN_BASELINE=""),
    )
    full = json.loads((root / "lintlang-full.json").read_text())
    assert len(full) == 2 and {item["file"]: item["verdict"] for item in full} == {
        "mixed inputs/AGENTS.md": "PASS",
        "mixed inputs/broken.py": "ERROR",
    }, full
    assert json.loads((root / "gl-code-quality-report.json").read_text()) == []
    assert result.returncode == 1, f"Mixed advisory inputs exited {result.returncode}"
    print("PASS advisory mode retained both reports and rejected malformed input")
