from flask import Blueprint, request, jsonify
from app.db.db import get_db
from app.security.security import hash_password, verify_password
from app.schemas.user import UserCreate, UserLogin, UserResponse

bp = Blueprint("auth", __name__)


@bp.post("/registration")
def register():
    data = request.get_json()
    try:
        user_data = UserCreate(**data)
    except Exception as e:
        return jsonify({"error": "Invalid data", "details": str(e)}), 400

    db = get_db()
    try:
        hashed, salt = hash_password(user_data.password)
        db.execute(
            "INSERT INTO users (username, password, salt) VALUES (?, ?, ?)",
            (user_data.username, hashed, salt)
        )
        db.commit()
        user_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        return jsonify(UserResponse(id=user_id, username=user_data.username).dict()), 201
    except db.IntegrityError:
        return jsonify({"error": "Username already exists"}), 409


@bp.post("/login")
def login():
    data = request.get_json()
    try:
        login_data = UserLogin(**data)
    except Exception as e:
        return jsonify({"error": "Invalid data", "details": str(e)}), 400

    db = get_db()
    user = db.execute(
        "SELECT id, username, password, salt FROM users WHERE username = ?",
        (login_data.username,)
    ).fetchone()

    if user and verify_password(login_data.password, user["password"], user["salt"]):
        return jsonify(UserResponse(id=user["id"], username=user["username"]).dict()), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401