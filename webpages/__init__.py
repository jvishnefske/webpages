import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

MIN_SECRET_KEY_LENGTH = 32
UPLOAD_FOLDER = './uploads'


def load_secret_key(environ=os.environ):
    """Return the Flask secret key from the SECRET_KEY environment variable.

    The key signs session cookies and CSRF tokens, so the app refuses to start
    without one rather than fall back to a value anyone could read.
    """
    key = environ.get("SECRET_KEY", "")
    if len(key) < MIN_SECRET_KEY_LENGTH:
        raise RuntimeError(
            "SECRET_KEY must be set to a random value of at least "
            f"{MIN_SECRET_KEY_LENGTH} characters, for example: "
            "export SECRET_KEY=\"$(python3 -c 'import secrets; print(secrets.token_hex(32))')\""
        )
    return key


app = Flask(__name__)
app.config['SECRET_KEY'] = load_secret_key()
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('WEBPAGES_DATABASE_URI', 'sqlite:///site.db')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALLOWED_EXTENSIONS'] = {'hpgl', 'plt'}

db = SQLAlchemy(app)
csrf = CSRFProtect(app)

from webpages import routes  # registers the views on the app above

with app.app_context():
    db.create_all()
