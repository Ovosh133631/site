from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from database import (
    init_db, check_access_key, get_all_users, check_user,
    grant_subscription, revoke_subscription, ban_user, unban_user, delete_user,
)
import os

app = Flask(__name__)
app.secret_key = os.urandom(32)


@app.before_request
def ensure_db():
    init_db()


def require_auth():
    return session.get("authenticated", False)


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login")
def login():
    if require_auth():
        return redirect(url_for("admin_panel"))
    return render_template("login.html")


@app.route("/admin")
def admin_panel():
    if not require_auth():
        return redirect(url_for("login"))
    return render_template("admin.html")


@app.route("/check")
def check_page():
    return render_template("check.html")


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json()
    key = data.get("key", "")
    if check_access_key(key):
        session["authenticated"] = True
        return jsonify({"status": "ok"})
    return jsonify({"status": "error", "message": "Неверный ключ доступа"}), 401


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.pop("authenticated", None)
    return jsonify({"status": "ok"})


@app.route("/api/users")
def api_users():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    return jsonify({"status": "ok", "users": get_all_users()})


@app.route("/api/ban", methods=["POST"])
def api_ban():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    ban_user(hwid)
    return jsonify({"status": "ok", "message": f"Юзер {hwid} забанен"})


@app.route("/api/unban", methods=["POST"])
def api_unban():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    unban_user(hwid)
    return jsonify({"status": "ok", "message": f"Юзер {hwid} разбанен"})


@app.route("/api/grant", methods=["POST"])
def api_grant():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    grant_subscription(hwid)
    return jsonify({"status": "ok", "message": f"Подписка выдана для {hwid}"})


@app.route("/api/revoke", methods=["POST"])
def api_revoke():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    revoke_subscription(hwid)
    return jsonify({"status": "ok", "message": f"Подписка удалена для {hwid}"})


@app.route("/api/delete", methods=["POST"])
def api_delete():
    if not require_auth():
        return jsonify({"status": "error"}), 401
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    delete_user(hwid)
    return jsonify({"status": "ok", "message": f"Юзер {hwid} удален"})


@app.route("/api/check", methods=["POST"])
def api_check():
    data = request.get_json()
    hwid = data.get("hwid", "").strip()
    if not hwid:
        return jsonify({"status": "error", "message": "HWID обязателен"}), 400
    user = check_user(hwid)
    if not user:
        return jsonify({"status": "not_found", "message": "HWID не найден"})
    if user["banned"]:
        return jsonify({"status": "banned", "message": "Вы забанены"})
    if not user["subscription_active"]:
        return jsonify({"status": "no_subscription", "message": "Нет активной подписки"})
    return jsonify({"status": "ok", "subscription": True, "message": "Доступ разрешен"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
