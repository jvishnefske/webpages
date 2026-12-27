"""run.py, setup.py and the model repr."""
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    ("environ_host", "expected"),
    [(None, "127.0.0.1"), ("0.0.0.0", "0.0.0.0")],
)
def test_run_py_serves_on_localhost_unless_told_otherwise(app, monkeypatch, environ_host, expected):
    calls = []
    monkeypatch.setattr(app, "run", lambda **kwargs: calls.append(kwargs))
    if environ_host is None:
        monkeypatch.delenv("WEBPAGES_HOST", raising=False)
    else:
        monkeypatch.setenv("WEBPAGES_HOST", environ_host)
    runpy.run_path(str(ROOT / "run.py"), run_name="__main__")
    assert calls == [{"host": expected}]


def test_run_py_does_nothing_when_imported(app, monkeypatch):
    calls = []
    monkeypatch.setattr(app, "run", lambda **kwargs: calls.append(kwargs))
    runpy.run_path(str(ROOT / "run.py"), run_name="run")
    assert calls == []


def test_setup_py_recreates_empty_tables(app):
    from webpages import db
    from webpages.models import FileInfo

    db.session.add(FileInfo(selected_file="cut.hpgl"))
    db.session.commit()
    assert db.session.query(FileInfo).count() == 1
    db.session.remove()
    runpy.run_path(str(ROOT / "setup.py"), run_name="__main__")
    assert db.session.query(FileInfo).count() == 0


def test_file_info_repr():
    from webpages.models import FileInfo

    assert repr(FileInfo(selected_file="cut.hpgl")) == "FileInfo('cut.hpgl')"
