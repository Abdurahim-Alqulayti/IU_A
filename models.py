from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(120), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20), default='student')   # 'student' | 'admin'
    avatar_url    = db.Column(db.String(255), nullable=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    progress      = db.relationship('Progress', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.email}>'


class Track(db.Model):
    __tablename__ = 'tracks'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(120), nullable=False)
    slug        = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon        = db.Column(db.String(50), default='💻')       # emoji or icon class
    color       = db.Column(db.String(20), default='#6366f1')  # accent color
    is_featured = db.Column(db.Boolean, default=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    modules     = db.relationship('Module', backref='track', lazy='dynamic',
                                  cascade='all, delete-orphan',
                                  order_by='Module.order')

    @property
    def module_count(self):
        return self.modules.count()

    def __repr__(self):
        return f'<Track {self.name}>'


class Module(db.Model):
    __tablename__ = 'modules'
    id          = db.Column(db.Integer, primary_key=True)
    track_id    = db.Column(db.Integer, db.ForeignKey('tracks.id'), nullable=False)
    code        = db.Column(db.String(20), nullable=False)   # e.g. ML1, ML2
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    order       = db.Column(db.Integer, default=0)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    lessons     = db.relationship('Lesson', backref='module', lazy='dynamic',
                                  cascade='all, delete-orphan',
                                  order_by='Lesson.order')

    @property
    def lesson_count(self):
        return self.lessons.count()

    def __repr__(self):
        return f'<Module {self.code}: {self.title}>'


class Lesson(db.Model):
    __tablename__ = 'lessons'
    id         = db.Column(db.Integer, primary_key=True)
    module_id  = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False)
    title      = db.Column(db.String(200), nullable=False)
    content    = db.Column(db.Text, nullable=True)   # HTML or Markdown content
    order      = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Lesson {self.title}>'


class Article(db.Model):
    __tablename__ = 'articles'
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    slug        = db.Column(db.String(200), unique=True, nullable=False)
    summary     = db.Column(db.String(400), nullable=True)
    content     = db.Column(db.Text, nullable=True)
    author_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    is_featured = db.Column(db.Boolean, default=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    author      = db.relationship('User', backref='articles')

    def __repr__(self):
        return f'<Article {self.title}>'


class Progress(db.Model):
    __tablename__ = 'progress'
    id                    = db.Column(db.Integer, primary_key=True)
    user_id               = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    module_id             = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False)
    completion_percentage = db.Column(db.Float, default=0.0)
    last_lesson_id        = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=True)
    updated_at            = db.Column(db.DateTime, default=datetime.utcnow,
                                      onupdate=datetime.utcnow)

    module      = db.relationship('Module', backref='progress_records')
    last_lesson = db.relationship('Lesson')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'module_id', name='uq_user_module'),
    )

    def __repr__(self):
        return f'<Progress user={self.user_id} module={self.module_id} {self.completion_percentage}%>'
