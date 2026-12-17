"""Tests for the CLI."""

import json
import subprocess
import sys

import pytest


def run_cli(*args, input_text=None):
    cmd = [sys.executable, "-m", "tier_planner.cli", *args]
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        input=input_text,
        cwd=".",
    )
    return res.returncode, res.stdout, res.stderr


def test_cli_help():
    code, out, err = run_cli("--help")
    assert code == 0
    assert "tier-planner" in out


def test_calculate_simple(tmp_path):
    data = {
        "tiers": [
            {
                "name": "Basic",
                "price_monthly": 5.00,
                "subscribers": 100,
                "platform": "substack",
            }
        ]
    }
    f = tmp_path / "tiers.json"
    f.write_text(json.dumps(data))

    code, out, err = run_cli("calculate", str(f))
    assert code == 0
    assert "Basic" in out
    assert "✅ Viable" in out or "⚠️ LOSS-MAKING" in out


def test_calculate_writes_file(tmp_path):
    data = {
        "tiers": [
            {
                "name": "Basic",
                "price_monthly": 5.00,
                "subscribers": 100,
                "platform": "substack",
            }
        ]
    }
    f = tmp_path / "tiers.json"
    f.write_text(json.dumps(data))
    out_file = tmp_path / "report.md"

    code, out, err = run_cli("calculate", str(f), "--output", str(out_file))
    assert code == 0
    assert out_file.exists()
    content = out_file.read_text()
    assert "Basic" in content


def test_calculate_json_format(tmp_path):
    data = {
        "tiers": [
            {
                "name": "Basic",
                "price_monthly": 5.00,
                "subscribers": 100,
                "platform": "substack",
            }
        ]
    }
    f = tmp_path / "tiers.json"
    f.write_text(json.dumps(data))

    code, out, err = run_cli("calculate", str(f), "--format", "json")
    assert code == 0
    parsed = json.loads(out)
    assert isinstance(parsed, list)
    assert parsed[0]["name"] == "Basic"


def test_check_lossing(tmp_path):
    # Viable tier
    data_ok = {
        "tiers": [
            {
                "name": "Good",
                "price_monthly": 10.00,
                "subscribers": 100,
                "platform": "substack",
            }
        ]
    }
    f_ok = tmp_path / "ok.json"
    f_ok.write_text(json.dumps(data_ok))
    code, out, err = run_cli("check", str(f_ok))
    assert code == 0
    assert "Good" in out
    assert "✅ Viable" in out

    # Loss-making tier
    data_bad = {
        "tiers": [
            {
                "name": "Bad",
                "price_monthly": 2.00,
                "subscribers": 10,
                "platform": "substack",
                "cost_per_subscriber_monthly": 5.00,
            }
        ]
    }
    f_bad = tmp_path / "bad.json"
    f_bad.write_text(json.dumps(data_bad))
    code, out, err = run_cli("check", str(f_bad))
    assert code == 0
    assert "Bad" in out
    assert "⚠️ LOSS-MAKING" in out


def test_calculate_missing_file():
    code, out, err = run_cli("calculate", "/nonexistent/path.json")
    assert code != 0
    assert "File not found" in err


def test_calculate_invalid_json(tmp_path):
    f = tmp_path / "bad.json"
    f.write_text("not valid json")
    code, out, err = run_cli("calculate", str(f))
    assert code != 0
    assert "Invalid JSON" in err
