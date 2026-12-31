import secrets

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import get_db_connection

user_bp = Blueprint("users", __name__)


@user_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not name or not email or not password:
        return jsonify({
            "error": "All fields are required."
        }), 400

    if len(password) < 6:
        return jsonify({
            "error": "Password must contain at least 6 characters."
        }), 400

    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email,
                generate_password_hash(password),
                "student"
            )
        )

        connection.commit()

        return jsonify({
            "message": "Student registered successfully!"
        }), 201

    except Exception:
        return jsonify({
            "error": "Email already registered or registration failed."
        }), 409

    finally:
        connection.close()


@user_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not email or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if not user or not check_password_hash(
            user["password"], password
        ):
            return jsonify({
                "error": "Invalid email or password."
            }), 401

        if user["role"] == "officer" and not user["department"]:
            return jsonify({
                "error": "Your department has not been assigned. Contact Admin."
            }), 403

        token = secrets.token_urlsafe(32)

        connection.execute(
            "UPDATE users SET api_token = ? WHERE id = ?",
            (token, user["id"])
        )

        connection.commit()

        return jsonify({
            "message": "Login successful!",
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "department": user["department"],
                "token": token
            }
        }), 200

    finally:
        connection.close()


@user_bp.route("/logout", methods=["POST"])
def logout():

    token = request.headers.get("Authorization", "").replace(
        "Bearer ", "", 1
    ).strip()

    if not token:
        return jsonify({
            "error": "Authentication required."
        }), 401

    connection = get_db_connection()

    try:
        connection.execute(
            "UPDATE users SET api_token = NULL WHERE api_token = ?",
            (token,)
        )
        connection.commit()

        return jsonify({
            "message": "Logged out successfully!"
        }), 200

    finally:
        connection.close()