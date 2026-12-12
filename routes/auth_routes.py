
import secrets
import hmac

from flask import (
    Blueprint,
    request,
    jsonify,
    render_template,
    redirect,
    session,
    g
)

from models.auth import Auth
from models.user import User
from models.login_limiter import LoginLimiter


auth_routes = Blueprint("auth_routes", __name__)


# =========================
# CSRF PROTECTION
# =========================

def csrf_token():

    if "csrf_token" not in session:

        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


def valid_csrf():

    expected = session.get("csrf_token")

    supplied = (
        request.headers.get("X-CSRF-Token")
        or request.form.get("csrf_token")
    )

    return (
        isinstance(expected, str)
        and isinstance(supplied, str)
        and hmac.compare_digest(
            expected.encode("utf-8"),
            supplied.encode("utf-8")
        )
    )


# =========================
# LOAD CURRENT USER
# =========================

def load_current_user():

    g.current_user = None

    user_id = session.get("user_id")

    version = session.get("session_version")

    if user_id is not None and version is not None:

        account = Auth.get_session_user(
            user_id,
            version
        )

        if account is None:

            session.clear()

        else:

            g.current_user = dict(account)


# =========================
# LOGIN
# =========================

@auth_routes.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":

        if g.current_user:

            return redirect("/")

        return render_template("login.html")


    if not valid_csrf():

        return render_template(
            "login.html",
            error="Invalid session. Please try again."
        ), 400


    email = request.form.get(
        "email", ""
    ).strip()

    password = request.form.get(
        "password", ""
    )

    ip_address = request.remote_addr or "unknown"


    if (
        not email
        or not password
        or len(email) > 254
        or len(password) > 128
    ):

        return render_template(
            "login.html",
            error="Invalid email or password"
        ), 401


    # Rate limiting
    if not LoginLimiter.allow_attempt(
        email,
        ip_address
    ):

        return render_template(
            "login.html",
            error=(
                "Too many login attempts. "
                "Please try again in 15 minutes."
            )
        ), 429, {
            "Retry-After": "900"
        }


    account = Auth.authenticate(
        email,
        password
    )


    if account is None:

        return render_template(
            "login.html",
            error="Invalid email or password"
        ), 401


    LoginLimiter.clear_account_attempts(
        email,
        ip_address
    )


    # Replace previous session information
    session.clear()

    session["user_id"] = account["user_id"]

    session["session_version"] = (
        account["session_version"]
    )

    session.permanent = True

    csrf_token()

    return redirect("/")


# =========================
# LOGOUT
# =========================

@auth_routes.route("/logout", methods=["POST"])
def logout():

    if not valid_csrf():

        return "Invalid CSRF token", 400

    session.clear()

    return redirect("/login")


# =========================
# CURRENT SESSION INFORMATION
# =========================

@auth_routes.route(
    "/api/auth/me",
    methods=["GET"]
)
def current_user():

    if g.current_user is None:

        return jsonify({
            "error": "Authentication required"
        }), 401

    return jsonify(g.current_user), 200


# =========================
# ADMIN PASSWORD MANAGEMENT
# =========================

@auth_routes.route(
    "/api/auth/users/<int:user_id>/password",
    methods=["PUT"]
)
def set_user_password(user_id):

    if (
        g.current_user is None
        or g.current_user["role"] != "Admin"
    ):

        return jsonify({
            "error": "Administrator access required"
        }), 403


    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request body"
        }), 400


    password = data.get("password")

    admin_password = data.get("admin_password")


    if (
        not isinstance(password, str)
        or not 12 <= len(password) <= 128
    ):

        return jsonify({
            "error": (
                "Password must contain "
                "12-128 characters"
            )
        }), 400


    if (
        not isinstance(admin_password, str)
        or not admin_password
        or len(admin_password) > 128
    ):

        return jsonify({
            "error": "Administrator password is required"
        }), 400


    # Rate-limit administrator password verification
    admin_email = g.current_user["email"]

    ip_address = request.remote_addr or "unknown"

    if not LoginLimiter.allow_attempt(
        admin_email,
        ip_address
    ):

        return jsonify({
            "error": "Too many attempts. Try again later."
        }), 429


    # Re-authenticate administrator
    account = Auth.authenticate(
        admin_email,
        admin_password
    )

    if (
        account is None
        or account["user_id"] !=
            g.current_user["user_id"]
    ):

        return jsonify({
            "error": "Incorrect administrator password"
        }), 403


    LoginLimiter.clear_account_attempts(
        admin_email,
        ip_address
    )


    user = User.get_by_id(user_id)

    if user is None:

        return jsonify({
            "error": "User not found"
        }), 404


    Auth.set_password(
        user_id,
        password
    )


    # Force re-login when changing own password
    requires_login = (
        user_id == g.current_user["user_id"]
    )

    if requires_login:

        session.clear()


    return jsonify({
        "message": "Password configured successfully",
        "requires_login": requires_login
    }), 200
