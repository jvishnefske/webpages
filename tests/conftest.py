import configparser
import datetime
import os
import secrets
import sys
import types

import pytest

# The app reads its configuration when the webpages package is first imported,
# so the environment is set here and the package is imported in the fixtures.
os.environ["SECRET_KEY"] = secrets.token_hex(32)
os.environ["WEBPAGES_DATABASE_URI"] = "sqlite:///:memory:"


class FakeWaApiClient:
    """Stands in for the wildapricot_api submodule: no network in tests."""

    def __init__(self):
        self.connected = True
        self.events = []
        self.event = {}
        self.requested_event_ids = []

    def ConnectAPI(self, api_key=None):
        return self.connected and bool(api_key)

    def GetUpcomingEvents(self):
        return self.events

    def GetEventByID(self, event_id):
        self.requested_event_ids.append(event_id)
        return self.event

    def WADateToDateTime(self, wa_date):
        return datetime.datetime.fromisoformat(wa_date)


sys.modules.setdefault("wildapricot_api", types.SimpleNamespace(WaApiClient=FakeWaApiClient))


CSRF_PROBE_PATH = "/csrf-probe"


@pytest.fixture(scope="session", autouse=True)
def csrf_probe_view():
    """A POST view that exists only in tests, registered before any request.

    The app has no POST view of its own yet, and CSRFProtect must guard every
    POST view, so the CSRF tests post here.
    """
    from webpages import app as webpages_app

    webpages_app.add_url_rule(CSRF_PROBE_PATH, "csrf_probe", lambda: "accepted", methods=["POST"])


@pytest.fixture()
def post_view():
    return CSRF_PROBE_PATH


@pytest.fixture()
def app():
    from webpages import app as webpages_app
    from webpages import db

    webpages_app.config.update(TESTING=True)
    with webpages_app.app_context():
        db.drop_all()
        db.create_all()
        yield webpages_app
        db.session.remove()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def wa_api(monkeypatch):
    from webpages import routes

    fake = FakeWaApiClient()
    settings = configparser.ConfigParser()
    settings.read_dict({"api": {"key": secrets.token_hex(8)}})
    monkeypatch.setattr(routes, "WA_API", fake)
    monkeypatch.setattr(routes, "config", settings)
    monkeypatch.setattr(routes, "CONNECT_RETRY_SECONDS", 0)
    return fake
