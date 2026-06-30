from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from database import get_db, hash_password
import bleach

auth = Blueprint("auth", __name__)

# ✅ Register route
@auth.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    # ✅ XSS protection - clean input
    username = bleach.clean(data["username"])
    password = data["password"]

    # ✅ SQL Injection protection - parameterized query
    db = get_db()
    existing_user = db.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if existing_user:
        return jsonify({"error": "Username already exists!"}), 400

    # ✅ First user gets admin role, rest get user role
    user_count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    role = "admin" if user_count == 0 else "user"

    hashed_password = hash_password(password)
    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (username, hashed_password, role)
    )
    db.commit()

    return jsonify({
        "message": f"Registration successful! You are registered as {role}!"
    }), 201

# ✅ Login route
@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    # ✅ XSS protection - clean input
    username = bleach.clean(data["username"])
    password = data["password"]

    # ✅ SQL Injection protection - parameterized query
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username, hash_password(password))
    ).fetchone()

    if not user:
        return jsonify({"error": "Invalid credentials!"}), 401

    # ✅ Create JWT token with string identity
    token = create_access_token(
        identity=str(user["id"]),
        additional_claims={
            "username": user["username"],
            "role": user["role"]
        }
    )

    return jsonify({
        "token": token,
        "username": user["username"],
        "role": user["role"],
        "user_id": user["id"]
    }), 200