from functools import wraps

from flask import Blueprint, jsonify, request, session

from backend.database.db import db
from backend.database.models import Farmer


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        farmer_id = session.get("farmer_id")
        if farmer_id is None:
            return jsonify({"error": "Authentication required."}), 401
        farmer = db.session.get(Farmer, farmer_id)
        if farmer is None:
            session.clear()
            return jsonify({"error": "Authentication required."}), 401
        return view(*args, **kwargs)

    return wrapped


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required."}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    if not name or len(name) > 120 or not email or len(email) > 255:
        return jsonify({"error": "Name and a valid email address are required."}), 400
    if not isinstance(password, str) or len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400
    if Farmer.query.filter_by(email=email).first():
        return jsonify({"error": "An account with that email already exists."}), 409

    farmer = Farmer(name=name, email=email)
    farmer.set_password(password)
    db.session.add(farmer)
    db.session.commit()
    session["farmer_id"] = farmer.id
    return jsonify({"farmer": farmer.to_dict()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required."}), 400

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    farmer = Farmer.query.filter_by(email=email).first()
    if not farmer or not isinstance(password, str) or not farmer.check_password(password):
        return jsonify({"error": "Email or password is incorrect."}), 401

    session.clear()
    session["farmer_id"] = farmer.id
    return jsonify({"farmer": farmer.to_dict()})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@auth_bp.get("/me")
@login_required
def me():
    farmer = db.session.get(Farmer, session["farmer_id"])
    return jsonify({"farmer": farmer.to_dict()})
