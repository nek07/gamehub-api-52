from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from flask import render_template, redirect, url_for, flash
from extensions import db
from models import User
from functools import wraps
from forms import RegistrationForm
auth_bp = Blueprint("auth", __name__)

# --- Декоратор для админа ---
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            return jsonify({"success": False, "message": "Недостаточно прав"}), 403
        return f(*args, **kwargs)
    return decorated



@auth_bp.route("/registration", methods=["GET", "POST"])
def registration():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            role="user"  # по умолчанию
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Регистрация успешна! Войдите в систему.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html", form=form)

# --- REGISTER ---
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")

    if not username or not email or not password:
        return jsonify({"success": False, "message": "username, email и password обязательны"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "message": "Username уже существует"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email уже существует"}), 409

    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    print(f"[LOG] Новый пользователь зарегистрирован: {username}")
    return jsonify({"success": True, "message": "Регистрация успешна", "data": {"id": user.id, "username": user.username, "role": user.role}}), 201

# --- LOGIN ---
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        print(f"[LOG] Ошибка логина: {username}")
        return jsonify({"success": False, "message": "Неверные учетные данные"}), 401

    login_user(user)
    print(f"[LOG] Пользователь вошел: {username}")
    return jsonify({"success": True, "message": "Вход успешен", "data": {"id": user.id, "username": user.username, "role": user.role}}), 200

# --- LOGOUT ---
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    username = current_user.username
    logout_user()
    print(f"[LOG] Пользователь вышел: {username}")
    return jsonify({"success": True, "message": "Выход выполнен"}), 200

# --- PROFILE ---
@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    # Проверяем, валидна ли кука сессии
    if current_user.is_authenticated:
        return jsonify({
            "success": True,
            "user": {
                "id": current_user.id,
                "username": current_user.username,
                "email": current_user.email,
                "role": current_user.role  # Обязательно для проверки прав на фронте
            }
        }), 200
    else:
        # Если куки нет или она просрочена
        return jsonify({
            "success": False, 
            "message": "Требуется авторизация"
        }), 401

@auth_bp.route("/make_admin", methods=["POST"])
@login_required
@admin_required
def make_admin_by_username():
    data = request.get_json()
    username = data.get("username")

    if not username:
        return jsonify({"success": False, "message": "username обязателен"}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"success": False, "message": "Пользователь не найден"}), 404

    if user.role == "admin":
        return jsonify({"success": False, "message": f"{username} уже администратор"}), 400

    user.role = "admin"
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Пользователю {username} выданы права администратора",
        "data": {"id": user.id, "username": user.username, "role": user.role}
    })

@auth_bp.route("/me")
def me():
    if not current_user.is_authenticated:
        return {"error": "Unauthorized"}, 401

    return {
        "user": {
            "id": current_user.id,
            "email": current_user.email
        }
    }