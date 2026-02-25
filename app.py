from flask import Flask
from extensions import db, login_manager
from api.auth import auth_bp
from api.games import games_bp
from api.admin import admin_bp
from me import me_bp
from config import Config
from api.posts import posts_bp
from flask_cors import CORS # type: ignore

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)
CORS(app, resources={r"/*": {
    "origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000"],
    "methods": ["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    "allow_headers": ["Content-Type", "Authorization"],
    "supports_credentials": True
}})
# Регистрация маршрутов
app.register_blueprint(auth_bp, url_prefix='/api')  
app.register_blueprint(games_bp, url_prefix='/api') 
app.register_blueprint(admin_bp, url_prefix='/api')  
app.register_blueprint(me_bp, url_prefix='/api')     
app.register_blueprint(posts_bp, url_prefix='/api') 
@app.route("/")
def index():
    return {"success": True, "message": "GameHub API running!"}

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
