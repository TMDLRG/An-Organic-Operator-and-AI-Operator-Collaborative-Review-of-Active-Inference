"""Test 0: the published report itself.

audit_tests_v2.py prints the report whose numbers the manuscript cites. These
tests run it the way CI and readers do (as a script) and check that:

    1. stdout is byte-identical to reference_output.txt, so pytest alone
       catches a drift in any printed value, not only the CI diff step;
    2. every summary line is PASS and the exit status is 0. The summary lines
       are computed from each test's own checks, so a broken check prints FAIL
       and exits 1.
"""

import functools
import pathlib
import subprocess
import sys

SUITE_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = SUITE_ROOT / "audit_tests_v2.py"
REFERENCE = SUITE_ROOT / "reference_output.txt"


@functools.lru_cache(maxsize=None)
def _run():
    return subprocess.run(
        [sys.executable, str(SCRIPT)], capture_output=True, cwd=SUITE_ROOT, check=False
    )


def test_output_matches_reference_byte_for_byte():
    assert _run().stdout == REFERENCE.read_bytes()


def test_every_summary_verdict_passes():
    result = _run()
    summary = result.stdout.decode("ascii").split("\nSUMMARY\n", 1)[1]
    assert summary.count(" PASS  ") == 11, summary
    assert " FAIL  " not in summary, summary
    assert result.returncode == 0
