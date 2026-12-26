import configparser
import logging
import time

from flask import abort, jsonify, render_template

from webpages import app, db
from webpages.models import FileInfo
from wildapricot_api import WaApiClient

log = logging.getLogger(__name__)

REGISTER_URL = "https://makeict.wildapricot.org/event-{event_id}"
NO_FILE_SELECTED = "No file selected"
CONNECT_ATTEMPTS = 3
CONNECT_RETRY_SECONDS = 5

WA_API = WaApiClient()

config = configparser.ConfigParser()
config.read('config.ini')


def connect_api():
    """Authenticate with Wild Apricot, or answer 503 when it stays unreachable."""
    api_key = config.get('api', 'key', fallback=None)
    if not api_key:
        log.error("config.ini has no [api] key; cannot reach Wild Apricot")
        abort(503)
    for attempt in range(1, CONNECT_ATTEMPTS + 1):
        if WA_API.ConnectAPI(api_key):
            return
        if attempt < CONNECT_ATTEMPTS:
            time.sleep(CONNECT_RETRY_SECONDS)
    abort(503)


def get_active_file():
    """Name of the most recently selected file, or a placeholder."""
    latest = db.session.execute(
        db.select(FileInfo).order_by(FileInfo.id.desc()).limit(1)
    ).scalar_one_or_none()
    if latest is None or not latest.selected_file:
        return NO_FILE_SELECTED
    return latest.selected_file


def instructor_from_tags(tags):
    """Instructor name from the first "label:name" event tag, if any."""
    for tag in tags or ():
        _, separator, rest = str(tag).partition(':')
        if separator:
            return rest.split(':', 1)[0]
    return None


def public_events(events):
    """Upcoming events for the public list, soonest first."""
    event_list = []
    for event in sorted(events, key=lambda item: item['StartDate']):
        if event['AccessLevel'] == 'AdminOnly' or 'test' in event['Name'].lower():
            continue
        start_date = WA_API.WADateToDateTime(event['StartDate'])
        event_list.append({
            "Id": event["Id"],
            "Name": event['Name'],
            "Date": start_date.strftime('%b %d %Y'),
            "Time": start_date.strftime('%I:%M %p'),
            "Register": REGISTER_URL.format(event_id=event['Id']),
        })
    return event_list


@app.route("/")
def main():
    return render_template('main.html', selected_file=get_active_file())


@app.route('/events', methods=['GET'])
def upcoming_events():
    connect_api()
    return render_template('events.html', events=public_events(WA_API.GetUpcomingEvents()))


@app.route("/event/<int:event_id>")
def event_details(event_id):
    connect_api()
    event = WA_API.GetEventByID(event_id)
    return jsonify({
        "Description": event.get("Details", {}).get("DescriptionHtml", ""),
        "Instructor": instructor_from_tags(event.get("Tags")),
    })
