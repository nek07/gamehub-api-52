from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Post, Game
from logger import logger  # <- импортируем логгер

posts_bp = Blueprint("posts", __name__, url_prefix="/posts")

# ---------------- GET ----------------
@posts_bp.route("/", methods=["GET"])
# @login_required
def get_posts():
    game_id = request.args.get("game_id")
    user_id = request.args.get("user_id")

    query = Post.query
    if game_id:
        query = query.filter_by(game_id=game_id)
    if user_id:
        query = query.filter_by(user_id=user_id)

    posts = query.all()
    data = [{
        "id": p.id,
        "title": p.title,
        "content": p.content,
        "author": p.author.username,
        "game": p.game.title,
        "created_at": p.created_at.isoformat()
    } for p in posts]

    logger.info(f"User {current_user.username} fetched posts (game_id={game_id}, user_id={user_id})")
    return jsonify({"success": True, "message": "Posts fetched", "data": data})

# ---------------- POST ----------------
@posts_bp.route("/", methods=["POST"])
# @login_required
def create_post():
    data = request.get_json()
    title = data.get("title")
    content = data.get("content")
    game_id = data.get("game_id")

    if not title or not content or not game_id:
        logger.warning(f"User {current_user.username} failed to create post: missing fields")
        return jsonify({"success": False, "message": "Все поля обязательны: title, content, game_id"}), 400

    game = Game.query.get(game_id)
    if not game:
        logger.warning(f"User {current_user.username} tried to create post for non-existing game {game_id}")
        return jsonify({"success": False, "message": "Игра не найдена"}), 404

    post = Post(title=title, content=content, user_id=current_user.id, game_id=game.id)
    db.session.add(post)
    db.session.commit()

    logger.info(f"User {current_user.username} created post {post.id} for game {game.title}")
    return jsonify({"success": True, "message": "Post created", "data": {"id": post.id, "title": post.title}}), 201

# ---------------- PUT ----------------
@posts_bp.route("/<int:post_id>", methods=["PUT"])
# @login_required
def update_post(post_id):
    post = Post.query.get_or_404(post_id)
    if current_user.id != post.user_id and current_user.role != "admin":
        logger.warning(f"User {current_user.username} attempted unauthorized update on post {post.id}")
        return jsonify({"success": False, "message": "Недостаточно прав"}), 403

    data = request.get_json()
    post.title = data.get("title", post.title)
    post.content = data.get("content", post.content)
    db.session.commit()

    logger.info(f"User {current_user.username} updated post {post.id}")
    return jsonify({"success": True, "message": "Post updated", "data": {"id": post.id, "title": post.title}})

# ---------------- DELETE ----------------
@posts_bp.route("/<int:post_id>", methods=["DELETE"])
# @login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if current_user.id != post.user_id and current_user.role != "admin":
        logger.warning(f"User {current_user.username} attempted unauthorized delete on post {post.id}")
        return jsonify({"success": False, "message": "Недостаточно прав"}), 403

    db.session.delete(post)
    db.session.commit()

    logger.info(f"User {current_user.username} deleted post {post.id}")
    return jsonify({"success": True, "message": "Post deleted"})
