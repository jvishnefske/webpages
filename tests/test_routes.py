import pytest


def test_main_shows_placeholder_without_a_selected_file(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"No file selected" in response.data


def test_main_shows_the_latest_selected_file(app, client):
    from webpages import db
    from webpages.models import FileInfo

    db.session.add_all([FileInfo(selected_file="old.hpgl"), FileInfo(selected_file="square_10mm.hpgl")])
    db.session.commit()
    assert b"square_10mm.hpgl" in client.get("/").data


def test_events_lists_public_events_with_https_register_links(client, wa_api):
    wa_api.events = [
        {"Id": 2, "Name": "Woodshop", "AccessLevel": "Public", "StartDate": "2027-01-06T10:00:00-06:00"},
        {"Id": 1, "Name": "Laser cutter", "AccessLevel": "Public", "StartDate": "2027-01-05T18:30:00-06:00"},
        {"Id": 3, "Name": "Board meeting", "AccessLevel": "AdminOnly", "StartDate": "2027-01-07T19:00:00-06:00"},
        {"Id": 4, "Name": "TEST event", "AccessLevel": "Public", "StartDate": "2027-01-08T19:00:00-06:00"},
    ]
    from webpages.routes import public_events

    events = public_events(wa_api.events)
    assert [event["Id"] for event in events] == [1, 2]
    assert events[0]["Register"] == "https://makeict.wildapricot.org/event-1"
    assert events[0]["Date"] == "Jan 05 2027"
    assert events[0]["Time"] == "06:30 PM"
    assert client.get("/events").status_code == 200


def test_event_details_returns_description_and_instructor(client, wa_api):
    wa_api.event = {"Details": {"DescriptionHtml": "<p>Intro</p>"}, "Tags": ["instructor:Sam"]}
    response = client.get("/event/42")
    assert response.status_code == 200
    assert response.get_json() == {"Description": "<p>Intro</p>", "Instructor": "Sam"}
    assert wa_api.requested_event_ids == [42]


@pytest.mark.parametrize("event_id", ["abc", "..", "1;Contacts", "-1"])
def test_event_details_only_accepts_numeric_ids(client, wa_api, event_id):
    assert client.get(f"/event/{event_id}").status_code == 404
    assert wa_api.requested_event_ids == []


def test_event_details_answers_503_when_wild_apricot_is_unreachable(client, wa_api):
    wa_api.connected = False
    assert client.get("/event/42").status_code == 503


def test_events_answer_503_without_an_api_key(client, wa_api, monkeypatch):
    import configparser

    from webpages import routes

    monkeypatch.setattr(routes, "config", configparser.ConfigParser())
    assert client.get("/events").status_code == 503


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        (["instructor:Sam"], "Sam"),
        (["featured", "instructor:Sam"], "Sam"),
        (["instructor:Sam:extra"], "Sam"),
        (["instructor:"], ""),
        ([], None),
        (None, None),
        (["no colon here"], None),
    ],
)
def test_instructor_from_tags(tags, expected):
    from webpages.routes import instructor_from_tags

    assert instructor_from_tags(tags) == expected
