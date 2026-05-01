import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:password@localhost/cs_platform'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # For SQLite during development (comment out MySQL line above and use this):
    # SQLALCHEMY_DATABASE_URI = 'sqlite:///cs_platform.db'
