from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from extensions import db

# Ассоциационная таблица M:N Game ↔ Genre
game_genre = db.Table(
    'game_genre',
    db.Column('game_id', db.Integer, db.ForeignKey('games.id'), primary_key=True),
    db.Column('genre_id', db.Integer, db.ForeignKey('genres.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)  # обязателен для Flask-Login
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), default="user")  # user / admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime)

    # связи
    games = db.relationship('Game', back_populates='owner', cascade="all, delete-orphan")
    posts = db.relationship('Post', back_populates='author', cascade="all, delete-orphan")
    likes = db.relationship('Like', back_populates='user', cascade="all, delete-orphan")

    # ---------------- PASSWORD UTILS ----------------
    def set_password(self, password: str):
        """Хеширует пароль"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Проверяет пароль"""
        return check_password_hash(self.password_hash, password)
    
    # ---------------- ROLE MANAGEMENT ----------------
    def make_admin(self):
        """Назначает пользователя администратором"""
        self.role = "admin"
        db.session.commit() # Сразу сохраняем изменения в БД

    def revoke_admin(self):
        """Разжалует администратора до обычного пользователя"""
        self.role = "user"
        db.session.commit() # Сразу сохраняем

    @property
    def is_admin(self):
        """Проверка, является ли пользователь админом (удобно для условий)"""
        return self.role == "admin"

# Flask-Login loader
from extensions import login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Game(db.Model):
    __tablename__ = 'games'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    release_year = db.Column(db.Integer)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Связи
    owner = db.relationship('User', back_populates='games')
    posts = db.relationship('Post', back_populates='game', cascade="all, delete-orphan")
    genres = db.relationship('Genre', secondary=game_genre, back_populates='games')

class Genre(db.Model):
    __tablename__ = 'genres'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    # Связи
    games = db.relationship('Game', secondary=game_genre, back_populates='genres')

class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('games.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Связи
    author = db.relationship('User', back_populates='posts')
    game = db.relationship('Game', back_populates='posts')
    likes = db.relationship('Like', back_populates='post', cascade="all, delete-orphan")

class Like(db.Model):
    __tablename__ = 'likes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'post_id', name='unique_user_post_like'),
    )

    # Связи
    user = db.relationship('User', back_populates='likes')
    post = db.relationship('Post', back_populates='likes')
