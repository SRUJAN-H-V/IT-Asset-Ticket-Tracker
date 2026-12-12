
import os
import sqlite3

from flask import Flask, jsonify, redirect

from database.database import initialize_database
from routes.user_routes import user_routes
from routes.asset_routes import asset_routes
from routes.ticket_routes import ticket_routes
from routes.dashboard_routes import dashboard_routes


app = Flask(__name__)


# =========================
# REGISTER ROUTES
# =========================

app.register_blueprint(user_routes)
app.register_blueprint(asset_routes)
app.register_blueprint(ticket_routes)
app.register_blueprint(dashboard_routes)


# =========================
# DATABASE ERROR HANDLING
# =========================

@app.errorhandler(sqlite3.OperationalError)
def handle_database_operational_error(error):

    app.logger.error(
        "Database operational error: %s",
        error
    )

    if "locked" in str(error).lower():

        return jsonify({
            "error": "Database is temporarily busy. Please try again."
        }), 503

    return jsonify({
        "error": "A database operation failed"
    }), 500


@app.errorhandler(sqlite3.DatabaseError)
def handle_database_error(error):

    app.logger.error(
        "Database error: %s",
        error
    )

    return jsonify({
        "error": "An unexpected database error occurred"
    }), 500


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    return redirect("/dashboard")


# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":

    initialize_database()

    debug_mode = (
        os.getenv("FLASK_DEBUG", "0") == "1"
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=debug_mode
    )
