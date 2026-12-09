"""Verify selected public upstream files without credentials or private sources."""

import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_PATHS = {
    "templates/code-quality.yml": "templates/code-quality.yml",
    "LICENSE": "LICENSE",
    "tests/fixtures/clean.yaml": "samples/clean_config.yaml",
    "tests/fixtures/bad.yaml": "samples/bad_tool_descriptions.yaml",
}
source = json.loads((ROOT / "SOURCE").read_text())
assert source["repository"] == "https://github.com/hermes-labs-ai/lintlang"
assert re.fullmatch(r"[0-9a-f]{40}", source["commit"])
assert set(source["files"]) == set(EXPECTED_PATHS)
offline = sys.argv[1:] == ["--offline"]
assert not sys.argv[1:] or offline, "Only --offline is supported"
for name, upstream_path in EXPECTED_PATHS.items():
    entry = source["files"][name]
    assert entry["upstream_path"] == upstream_path
    expected = entry["sha256"]
    assert re.fullmatch(r"[0-9a-f]{64}", expected)
    data = (ROOT / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, name
    if not offline:
        url = (
            "https://raw.githubusercontent.com/hermes-labs-ai/lintlang/"
            + source["commit"] + "/" + upstream_path
        )
        with urllib.request.urlopen(url, timeout=30) as response:
            assert response.read() == data, name + ": upstream bytes differ"
    print("PASS public source:", name)
