from flask import Blueprint, request, jsonify,render_template, redirect, url_for, flash
from extensions import db
from models import Game, User
from flask_login import login_required, current_user
from api.auth import admin_required
from extensions import db
from models import Game
from forms import GameForm

games_bp = Blueprint("games", __name__)

@games_bp.route("/add", methods=["GET", "POST"])
# @login_required
def add_game():
    form = GameForm()
    if form.validate_on_submit():
        game = Game(
            title=form.title.data,
            description=form.description.data,
            release_year=form.release_year.data,
            owner_id=current_user.id  # привязываем к текущему пользователю
        )
        db.session.add(game)
        db.session.commit()
        flash("Игра добавлена!", "success")
        return redirect(url_for("games.add_game"))
    return render_template("add_game.html", form=form)



# ---------------------- Получить игры с пагинацией и фильтрацией ----------------------
@games_bp.route("/games", methods=["GET"])
# @login_required
def all_games():
    print("ok")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    search = request.args.get("search", "", type=str)
    genre_filter = request.args.get("genre", "", type=str)
    rating_filter = request.args.get("rating", type=float)

    query = Game.query

    # Поиск по названию
    if search:
        query = query.filter(Game.title.ilike(f"%{search}%"))

    # # Фильтрация по жанру
    # if genre_filter:
    #     query = query.join(Game.genres).filter(Genre.name.ilike(f"%{genre_filter}%"))

    # Фильтрация по рейтингу
    if rating_filter:
        query = query.filter(Game.rating == rating_filter)

    paginated = query.order_by(Game.id.desc()).paginate(page=page, per_page=per_page, error_out=False)

    data = [
        {
            "id": g.id,
            "title": g.title,
            "owner": g.owner.username,
            "release_year": g.release_year,
            "genres": [genre.name for genre in g.genres],
            "rating": getattr(g, "rating", None)
        }
        for g in paginated.items
    ]

    return jsonify({
        "success": True,
        "message": "Список игр",
        "page": paginated.page,
        "pages": paginated.pages,
        "total": paginated.total,
        "data": data
    })

# --- Создать игру ---
@games_bp.route("/games", methods=["POST"])
def create_game():
    data = request.get_json()
    
    # 1. Получаем данные
    title = data.get("title")
    description = data.get("description")
    release_year = data.get("release_year")

    # 2. Валидация (зеркалим то, что на фронте)
    errors = []
    if not title:
        errors.append("Title is required")
    if not description:
        errors.append("Description is required")
    if not release_year:
        errors.append("Release year is required")
    
    # Дополнительная проверка года (число ли это?)
    try:
        release_year = int(release_year)
    except (ValueError, TypeError):
        errors.append("Release year must be a number")

    # Если есть ошибки, возвращаем их
    if errors:
        return jsonify({"success": False, "message": "Ошибка валидации", "errors": errors}), 400

    # 3. Создаем игру
    # Обрати внимание: в JSON поле называется 'release_year', 
    # а в модели базы данных скорее всего просто 'year' (проверь свою модель!)
    try:
        game = Game(
            title=title, 
            description=description, 
            release_year=release_year,  # <-- Тут маппим release_year в year
            owner=current_user
        )
        
        db.session.add(game)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Игра успешно создана",
            "data": {
                "id": game.id, 
                "title": game.title,
                "description": game.description,
                "release_year": game.release_year,
                "owner": current_user.username
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": f"Ошибка сервера: {str(e)}"}), 500

# --- Удаление игры ---
@games_bp.route("/<int:game_id>", methods=["DELETE"])
# @login_required
def delete_game(game_id):
    game = Game.query.get_or_404(game_id)
    if current_user.role != "admin" and game.owner_id != current_user.id:
        return jsonify({"success": False, "message": "Недостаточно прав"}), 403

    db.session.delete(game)
    db.session.commit()
    return jsonify({"success": True, "message": "Игра удалена"})
