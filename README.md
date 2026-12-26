A test environment for building dynamic webpages for the makerspace.

Dependencies
* Python 3.13
* The packages in `requirements.txt` (Flask, Flask-SQLAlchemy, Flask-WTF), pinned with hashes
* The `wildapricot_api` git submodule

Install
* Clone repository
  * git clone git@github.com:MakeICT/Webpages
* Pull submodules
  * git submodule update --init
* Install dependencies
  * python3 -m pip install --require-hashes -r requirements.txt

Configuration
* `SECRET_KEY` (required): a random value of at least 32 characters. It signs
  session cookies and CSRF tokens, so keep it private and never commit it. The
  app refuses to start without it. Generate one with
  `python3 -c 'import secrets; print(secrets.token_hex(32))'`.
* `config.ini` with an `[api]` section whose `key` is the Wild Apricot API key
  (kept out of git). Without it the events pages answer 503.
* `WEBPAGES_DATABASE_URI` (optional): SQLAlchemy database URL, default
  `sqlite:///site.db` (created in `instance/` on first start; `python3 setup.py`
  recreates the tables).
* `WEBPAGES_HOST` (optional): address to listen on, default `127.0.0.1`; set
  `0.0.0.0` to serve the local network.
* `FLASK_DEBUG=1` (optional, development only) turns on Flask's debugger.

Run
* export SECRET_KEY=...   (see above)
* python3 run.py
* For local development, `./dev.sh` makes up a throwaway `SECRET_KEY` for that
  run when none is set.

Tests
* python3 -m pip install --require-hashes -r requirements-dev.txt
* python3 -m pytest
* CI (`.github/workflows/ci.yml`) runs them on every pull request and push to master.
