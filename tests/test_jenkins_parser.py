from pathlib import Path

from app.jenkins_parser import parse_console_log
from app.terraform_validator import strip_code_fences

LOG = Path(__file__).resolve().parent.parent.joinpath("examples/failed_jenkins_log.txt").read_text()


def test_finds_failed_stage():
    parsed = parse_console_log(LOG)
    assert parsed["result"] == "FAILURE"
    assert parsed["failed_stage"] == "Push to ECR"
    assert any("authorization token has expired" in s for s in parsed["error_snippets"])


def test_success_log_has_no_snippets():
    parsed = parse_console_log("[Pipeline] { (Build)\nall good\nFinished: SUCCESS")
    assert parsed["result"] == "SUCCESS"
    assert parsed["error_snippets"] == []


def test_strip_code_fences():
    assert strip_code_fences("```hcl\nresource \"x\" \"y\" {}\n```") == 'resource "x" "y" {}\n'
