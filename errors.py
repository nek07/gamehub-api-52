from flask import jsonify
from extensions import db

def register_error_handlers(app):
    # 404 Not Found
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"success": False, "message": "Ресурс не найден"}), 404

    # 500 Internal Server Error
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"success": False, "message": "Внутренняя ошибка сервера"}), 500

    # 403 Forbidden
    @app.errorhandler(403)
    def forbidden_error(error):
        return jsonify({"success": False, "message": "Доступ запрещен"}), 403

    # 400 Bad Request
    @app.errorhandler(400)
    def bad_request_error(error):
        return jsonify({"success": False, "message": "Неверный запрос"}), 400
