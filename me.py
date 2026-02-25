from flask import Blueprint, jsonify
from flask_login import login_required, current_user

me_bp = Blueprint("me", __name__, url_prefix="/me")

# --- Список игр текущего пользователя ---
@me_bp.route("/games", methods=["GET"])
@login_required
def my_games():
    games = current_user.games
    return jsonify({
        "success": True,
        "message": "Список ваших игр",
        "data": [{"id": g.id, "title": g.title} for g in games]
    })
