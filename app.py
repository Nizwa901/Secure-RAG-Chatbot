import os
import bleach
from flask import Flask, request, jsonify, render_template
from flask_socketio import SocketIO, emit
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, verify_jwt_in_request, get_jwt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS
from dotenv import load_dotenv
from database import init_db, get_db
from auth import auth
from rag import upload_document, get_rag_response, delete_document, get_uploaded_files

load_dotenv()

app = Flask(__name__)

# ✅ Secret keys
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

# ✅ Security features
jwt = JWTManager(app)
CORS(app)
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)
socketio = SocketIO(app)

# ✅ Firewall - blocked IPs
BLOCKED_IPS = ["192.168.1.100"]

@app.before_request
def firewall():
    if request.remote_addr in BLOCKED_IPS:
        return jsonify({"error": "Access denied!"}), 403

# ✅ Register auth routes
app.register_blueprint(auth, url_prefix="/auth")

# ✅ Home page
@app.route("/")
def home():
    return render_template("login.html")

# ✅ Register page
@app.route("/register")
def register_page():
    return render_template("register.html")

# ✅ Chat page
@app.route("/chat")
def chat():
    return render_template("chat.html")

# ✅ Upload page
@app.route("/upload")
def upload_page():
    return render_template("upload.html")

# ✅ Upload document route - only admin!
@app.route("/upload-doc", methods=["POST"])
@limiter.limit("10 per hour")
def upload_doc():
    try:
        verify_jwt_in_request(verify_type=False)
        user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get("role")

        # ✅ AuthZ - only admin can upload!
        if role != "admin":
            return jsonify({"error": "Access denied! Only admins can upload files!"}), 403

    except Exception as e:
        print("JWT Error:", str(e))
        return jsonify({"error": str(e)}), 401

    if "file" not in request.files:
        return jsonify({"error": "No file!"}), 400

    files = request.files.getlist("file")

    if not files:
        return jsonify({"error": "No files selected!"}), 400

    uploaded = []
    failed = []

    for file in files:
        filename = bleach.clean(file.filename)

        if not filename.endswith((".pdf", ".txt")):
            failed.append(filename)
            continue

        file_path = os.path.join("uploads", filename)
        file.save(file_path)

        if upload_document(file_path, filename):
            uploaded.append(filename)
        else:
            failed.append(filename)

    return jsonify({
        "message": f"Uploaded: {', '.join(uploaded)}",
        "failed": failed
    }), 200

# ✅ Get uploaded files list
@app.route("/documents", methods=["GET"])
def get_documents():
    try:
        verify_jwt_in_request(verify_type=False)
    except Exception as e:
        return jsonify({"error": str(e)}), 401

    files = get_uploaded_files()
    return jsonify({"files": files}), 200

# ✅ Delete document - only admin!
@app.route("/delete-doc/<filename>", methods=["DELETE"])
def delete_doc(filename):
    try:
        verify_jwt_in_request(verify_type=False)
        claims = get_jwt()
        role = claims.get("role")

        # ✅ AuthZ - only admin can delete!
        if role != "admin":
            return jsonify({"error": "Access denied! Only admins can delete files!"}), 403

    except Exception as e:
        return jsonify({"error": str(e)}), 401

    # Delete from ChromaDB
    filename = bleach.clean(filename)
    if delete_document(filename):
        # Also delete from uploads folder
        file_path = os.path.join("uploads", filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({"message": f"{filename} deleted!"}), 200

    return jsonify({"error": "Delete failed!"}), 500

# ✅ Chat history route
@app.route("/history", methods=["GET"])
def history():
    try:
        verify_jwt_in_request(verify_type=False)
        user_id = get_jwt_identity()
    except Exception as e:
        return jsonify({"error": str(e)}), 401

    db = get_db()
    chats = db.execute(
        "SELECT message, response, timestamp FROM chat_history WHERE user_id = ? ORDER BY timestamp DESC LIMIT 20",
        (user_id,)
    ).fetchall()
    return jsonify({"history": [dict(c) for c in chats]}), 200

# ✅ WebSocket chat
@socketio.on("message")
def handle_message(data):
    question = bleach.clean(data.get("message", ""))
    user_id = data.get("user_id")

    # Get RAG response with source
    result = get_rag_response(question)
    answer = result["answer"]
    sources = result["source"]

    # Save to database
    db = get_db()
    db.execute(
        "INSERT INTO chat_history (user_id, message, response) VALUES (?, ?, ?)",
        (user_id, question, answer)
    )
    db.commit()

    # Send response back with source
    emit("response", {
        "message": answer,
        "sources": sources
    })

if __name__ == "__main__":
    init_db()
    socketio.run(app, debug=True)