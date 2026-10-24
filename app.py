"""Main file: builds the Flask app, registers every route, starts the SAP sync."""
import os

from flask import Flask

import config
from database import init_app, init_db
from routes import ALL_BLUEPRINTS
from sap_sync import start_sync


def create_app():
    app = Flask(__name__)
    app.secret_key = config.SECRET_KEY
    if config.ADMIN_PASS == "teacher123" or config.SECRET_KEY == "change-this-secret":
        print("WARNING: default ADMIN_PASS / SECRET_KEY in use. Set them before sharing the link with anyone.")
    app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=config.HTTPS, MAX_CONTENT_LENGTH=1_000_000)
    init_app(app)
    init_db()
    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)
    if config.AUTO_SYNC:
        start_sync()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
