import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "super-secret-key"   # обязательно
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False       # если работаешь на http
    SESSION_TYPE = "filesystem"
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SAMESITE = None
    SESSION_COOKIE_SECURE = False