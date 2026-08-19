import os
from pathlib import Path
import subprocess
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = PROJECT_ROOT / "polytrade-quant-skill"
sys.path.insert(0, str(SKILL_ROOT))

from src.intent_parser import IntentType, parse_intent


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("view balance", IntentType.GET_BALANCE),
        ("start strategy alpha", IntentType.START_STRATEGY),
        ("stop strategy alpha", IntentType.STOP_STRATEGY),
        ("show all strategies", IntentType.LIST_STRATEGIES),
    ],
)
def test_intent_parser_prefers_specific_action(text, expected):
    assert parse_intent(text)["intent"] is expected


@pytest.mark.parametrize(
    "path",
    [
        "polytrade-quant-skill/src/commands.py",
        "polytrade-quant-skill/examples/demo.py",
    ],
)
def test_skill_entrypoint_can_be_loaded_from_project_root(path):
    command = [
        sys.executable,
        "-c",
        "import runpy; runpy.run_path(%r, run_name='entrypoint_test')" % path,
    ]
    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        env={**os.environ, "PYTHONPATH": ""},
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
