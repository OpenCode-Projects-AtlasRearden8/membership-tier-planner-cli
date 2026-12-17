"""Tests for the LLM helper (mocked / offline)."""

import subprocess
import sys

import pytest


def run_llm(*args, input_text=None):
    cmd = [sys.executable, "-m", "tier_planner.llm", *args]
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        input=input_text,
        cwd=".",
    )
    return res.returncode, res.stdout, res.stderr


def test_llm_missing_endpoint_guides_user():
    code, out, err = run_llm("MyTier", "--price", "5.0", "--platform", "substack")
    # When Ollama is not running, should get a ConnectionError with helpful text
    assert code != 0
    assert "Could not reach the model endpoint" in err or "Could not reach" in out
    # Should guide the user to Ollama or manual writing
    assert "Ollama" in err or "Ollama" in out

