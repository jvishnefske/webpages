import os

from webpages import app

if __name__ == "__main__":
    # Listens on localhost unless WEBPAGES_HOST says otherwise (for example
    # 0.0.0.0 to serve the LAN). The debugger is on only with FLASK_DEBUG=1.
    app.run(host=os.environ.get("WEBPAGES_HOST", "127.0.0.1"))
