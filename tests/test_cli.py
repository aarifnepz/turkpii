import io
import json
import os
import subprocess
import sys

import pytest

from turkpii.cli import main

from .conftest import TCKN_A


def run(argv, stdin="", monkeypatch=None, capsys=None):
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
    code = main(argv)
    return code, capsys.readouterr().out


def test_stdin_to_stdout(monkeypatch, capsys):
    code, out = run(["--names", "gazetteer"], f"Ahmet Yılmaz TC {TCKN_A}", monkeypatch, capsys)
    assert code == 0
    assert out == "[AD] TC [TCKN]"


def run_piped(argv, data):
    """Run the real CLI with bytes on stdin and a Windows style (non UTF-8) locale."""
    env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1254"}
    cmd = [sys.executable, "-m", "turkpii", "--names", "gazetteer", *argv]
    return subprocess.run(cmd, input=data, capture_output=True, env=env, timeout=60)


def test_piped_text_is_utf8_whatever_the_locale():
    proc = run_piped([], f"Ahmet Yılmaz aradı, TC {TCKN_A}".encode())
    assert proc.returncode == 0
    assert proc.stdout.decode("utf-8") == "[AD] aradı, TC [TCKN]"


def test_encoding_option_applies_to_piped_text():
    proc = run_piped(["--encoding", "cp857"], "Ahmet Yılmaz aradı".encode("cp857"))
    assert proc.returncode == 0
    assert proc.stdout.decode("cp857") == "[AD] aradı"


def test_input_in_the_wrong_encoding_is_an_error():
    proc = run_piped([], "Ahmet Yılmaz aradı".encode("cp1254"))
    assert proc.returncode == 2
    assert proc.stdout == b""
    assert b"--encoding" in proc.stderr
    assert b"Ahmet" not in proc.stderr


def test_files(tmp_path, monkeypatch, capsys):
    src = tmp_path / "in.txt"
    dst = tmp_path / "out.txt"
    src.write_text("Tel: 0532 000 00 00\n", encoding="utf-8")
    assert main([str(src), "-o", str(dst), "--names", "off", "--style", "pseudonym", "--labels", "en"]) == 0
    assert dst.read_text(encoding="utf-8") == "Tel: [PHONE_1]\n"


def test_json_output(monkeypatch, capsys):
    _, out = run(["--json", "--names", "off", "--style", "pseudonym"], "mail: a@example.com", monkeypatch, capsys)
    data = json.loads(out)
    assert data["text"] == "mail: [EPOSTA_1]"
    assert data["entities"][0]["type"] == "EMAIL"
    assert data["mapping"] == {"[EPOSTA_1]": "a@example.com"}


def test_detect_only(monkeypatch, capsys):
    _, out = run(["--detect", "--names", "off"], f"TC {TCKN_A}", monkeypatch, capsys)
    assert json.loads(out) == [{"type": "TCKN", "start": 3, "end": 14, "text": TCKN_A, "score": 1.0, "source": "regex"}]


def test_only_and_exclude(monkeypatch, capsys):
    _, out = run(["--only", "TCKN", "--names", "off"], f"TC {TCKN_A} mail a@example.com", monkeypatch, capsys)
    assert out == "TC [TCKN] mail a@example.com"
    _, out = run(["--exclude", "email", "--names", "off"], f"TC {TCKN_A} mail a@example.com", monkeypatch, capsys)
    assert out == "TC [TCKN] mail a@example.com"


def test_no_validate(monkeypatch, capsys):
    _, out = run(["--no-validate", "--names", "off"], "TC 12345678951", monkeypatch, capsys)
    assert out == "TC [TCKN]"


def test_bad_type_is_reported(monkeypatch, capsys):
    with pytest.raises(SystemExit):
        main(["--only", "PASSPORT"])
    assert "Unknown entity type" in capsys.readouterr().err


def test_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert "turkpii" in capsys.readouterr().out
