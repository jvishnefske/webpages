import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

import pytest

REPO_DIR = Path(__file__).resolve().parent.parent
CSRF_FIELD = re.compile(r'name="csrf_token" value="([^"]+)"')


def test_post_without_csrf_token_is_rejected(client, post_view):
    response = client.post(post_view)
    assert response.status_code == 400
    assert b"CSRF" in response.data


def test_post_with_forged_csrf_token_is_rejected(client, post_view):
    response = client.post(post_view, data={"csrf_token": "forged"})
    assert response.status_code == 400


def test_post_with_the_token_from_the_page_is_accepted(client, post_view):
    page = client.get("/").get_data(as_text=True)
    match = CSRF_FIELD.search(page)
    assert match, "the form on / has no csrf_token field"
    response = client.post(post_view, data={"csrf_token": match.group(1)})
    assert response.status_code == 200
    assert response.data == b"accepted"


@pytest.mark.parametrize("secret_key", [None, "", "too-short"])
def test_app_refuses_to_start_without_a_secret_key(secret_key):
    env = {key: value for key, value in os.environ.items() if key != "SECRET_KEY"}
    if secret_key is not None:
        env["SECRET_KEY"] = secret_key
    result = subprocess.run(
        [sys.executable, "-c", "import webpages"],
        cwd=REPO_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode != 0
    assert "SECRET_KEY must be set" in result.stderr


def test_load_secret_key_returns_the_configured_value(app):
    from webpages import load_secret_key

    key = secrets.token_hex(20)
    assert load_secret_key({"SECRET_KEY": key}) == key
    with pytest.raises(RuntimeError, match="SECRET_KEY must be set"):
        load_secret_key({})


def test_event_names_cannot_break_out_of_the_angular_expression(client, wa_api):
    wa_api.events = [{
        "Id": 7,
        "Name": "Laser' + alert(1) + '</div><script>alert(2)</script>{{7*7}}",
        "AccessLevel": "Public",
        "StartDate": "2027-01-05T18:30:00-06:00",
    }]
    page = client.get("/events").get_data(as_text=True)
    init = re.search(r"ng-init='events = ([^']*)'", page)
    assert init, "events are not rendered into a single-quoted ng-init"
    assert "<script>alert(2)" not in page
    assert "\\u0027" in init.group(1)
    assert "\\u003c/div\\u003e" in init.group(1)
