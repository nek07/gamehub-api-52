from flask_login import login_required, current_user
from models import User, Game
from api.auth import admin_required
from flask import Blueprint, jsonify, request
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# --- Список всех пользователей ---
@admin_bp.route("/users", methods=["GET"])
# @login_required
# @admin_required
def all_users():
    users = User.query.all()
    return jsonify({
        "success": True,
        "message": "Список всех пользователей",
        "data": [{"id": u.id, "username": u.username, "email": u.email, "role": u.role} for u in users]
    })

# --- Список всех игр в системе ---
@admin_bp.route("/games", methods=["GET"])
# @login_required
# @admin_required
def all_games_admin():
    games = Game.query.all()
    return jsonify({
        "success": True,
        "message": "Список всех игр",
        "data": [{"id": g.id, "title": g.title, "owner": g.owner.username} for g in games]
    })



@admin_bp.route('/promote', methods=['POST'])
def promote_user_to_admin():
    # 2. Получаем username из JSON тела запроса
    data = request.get_json()
    target_username = data.get('username')

    if not target_username:
        return jsonify({"success": False, "message": "Поле 'username' обязательно"}), 400

    # 3. Ищем пользователя по имени
    user_to_promote = User.query.filter_by(username=target_username).first()

    if not user_to_promote:
        return jsonify({"success": False, "message": f"Пользователь '{target_username}' не найден"}), 404

    # 4. Выдаем права
    # (Метод make_admin() внутри себя уже делает db.session.commit())
    user_to_promote.make_admin()


    return jsonify({
        "success": True, 
        "message": f"Пользователь {target_username} теперь администратор!"
    }), 200