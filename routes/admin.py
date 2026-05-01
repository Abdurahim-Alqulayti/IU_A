from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import login_required, current_user
from models import Track, Module, Lesson, Article, User, Progress
from app import db
from functools import wraps
import re

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return login_required(decorated)


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text


# ── Dashboard ────────────────────────────────────────────────────────────────

@admin_bp.route('/')
@admin_required
def dashboard():
    stats = {
        'users':   User.query.count(),
        'tracks':  Track.query.count(),
        'modules': Module.query.count(),
        'lessons': Lesson.query.count(),
    }
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, recent_users=recent_users)


# ── Tracks ───────────────────────────────────────────────────────────────────

@admin_bp.route('/tracks')
@admin_required
def tracks():
    all_tracks = Track.query.order_by(Track.name).all()
    return render_template('admin/tracks.html', tracks=all_tracks)


@admin_bp.route('/tracks/new', methods=['GET', 'POST'])
@admin_required
def new_track():
    if request.method == 'POST':
        data = request.get_json() or request.form
        name  = data.get('name', '').strip()
        slug  = slugify(name)
        # ensure unique slug
        base, counter = slug, 1
        while Track.query.filter_by(slug=slug).first():
            slug = f'{base}-{counter}'; counter += 1

        track = Track(
            name=name, slug=slug,
            description=data.get('description', ''),
            icon=data.get('icon', '💻'),
            color=data.get('color', '#6366f1'),
            is_featured=bool(data.get('is_featured'))
        )
        db.session.add(track); db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'id': track.id})
        flash('Track created!', 'success')
        return redirect(url_for('admin.tracks'))
    return render_template('admin/track_form.html', track=None)


@admin_bp.route('/tracks/<int:track_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_track(track_id):
    track = Track.query.get_or_404(track_id)
    if request.method == 'POST':
        data = request.get_json() or request.form
        track.name        = data.get('name', track.name).strip()
        track.description = data.get('description', track.description)
        track.icon        = data.get('icon', track.icon)
        track.color       = data.get('color', track.color)
        track.is_featured = bool(data.get('is_featured'))
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True})
        flash('Track updated!', 'success')
        return redirect(url_for('admin.tracks'))
    return render_template('admin/track_form.html', track=track)


@admin_bp.route('/tracks/<int:track_id>/delete', methods=['POST'])
@admin_required
def delete_track(track_id):
    track = Track.query.get_or_404(track_id)
    db.session.delete(track); db.session.commit()
    if request.is_json:
        return jsonify({'success': True})
    flash('Track deleted.', 'info')
    return redirect(url_for('admin.tracks'))


# ── Modules ───────────────────────────────────────────────────────────────────

@admin_bp.route('/modules')
@admin_required
def modules():
    all_modules = Module.query.join(Track).order_by(Track.name, Module.order).all()
    all_tracks  = Track.query.order_by(Track.name).all()
    return render_template('admin/modules.html', modules=all_modules, tracks=all_tracks)


@admin_bp.route('/modules/new', methods=['GET', 'POST'])
@admin_required
def new_module():
    if request.method == 'POST':
        data = request.get_json() or request.form
        mod = Module(
            track_id=int(data.get('track_id')),
            code=data.get('code', '').strip().upper(),
            title=data.get('title', '').strip(),
            description=data.get('description', ''),
            order=int(data.get('order', 0))
        )
        db.session.add(mod); db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'id': mod.id})
        flash('Module created!', 'success')
        return redirect(url_for('admin.modules'))
    tracks = Track.query.order_by(Track.name).all()
    return render_template('admin/module_form.html', module=None, tracks=tracks)


@admin_bp.route('/modules/<int:module_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_module(module_id):
    mod = Module.query.get_or_404(module_id)
    if request.method == 'POST':
        data = request.get_json() or request.form
        mod.track_id    = int(data.get('track_id', mod.track_id))
        mod.code        = data.get('code', mod.code).strip().upper()
        mod.title       = data.get('title', mod.title).strip()
        mod.description = data.get('description', mod.description)
        mod.order       = int(data.get('order', mod.order))
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True})
        flash('Module updated!', 'success')
        return redirect(url_for('admin.modules'))
    tracks = Track.query.order_by(Track.name).all()
    return render_template('admin/module_form.html', module=mod, tracks=tracks)


@admin_bp.route('/modules/<int:module_id>/delete', methods=['POST'])
@admin_required
def delete_module(module_id):
    mod = Module.query.get_or_404(module_id)
    db.session.delete(mod); db.session.commit()
    if request.is_json:
        return jsonify({'success': True})
    flash('Module deleted.', 'info')
    return redirect(url_for('admin.modules'))


# ── Lessons ───────────────────────────────────────────────────────────────────

@admin_bp.route('/lessons')
@admin_required
def lessons():
    all_lessons = Lesson.query.join(Module).order_by(Module.id, Lesson.order).all()
    all_modules = Module.query.join(Track).order_by(Track.name, Module.order).all()
    return render_template('admin/lessons.html', lessons=all_lessons, modules=all_modules)


@admin_bp.route('/lessons/new', methods=['GET', 'POST'])
@admin_required
def new_lesson():
    if request.method == 'POST':
        data = request.get_json() or request.form
        les = Lesson(
            module_id=int(data.get('module_id')),
            title=data.get('title', '').strip(),
            content=data.get('content', ''),
            order=int(data.get('order', 0))
        )
        db.session.add(les); db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'id': les.id})
        flash('Lesson created!', 'success')
        return redirect(url_for('admin.lessons'))
    modules = Module.query.join(Track).order_by(Track.name, Module.order).all()
    return render_template('admin/lesson_form.html', lesson=None, modules=modules)


@admin_bp.route('/lessons/<int:lesson_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_lesson(lesson_id):
    les = Lesson.query.get_or_404(lesson_id)
    if request.method == 'POST':
        data = request.get_json() or request.form
        les.module_id = int(data.get('module_id', les.module_id))
        les.title     = data.get('title', les.title).strip()
        les.content   = data.get('content', les.content)
        les.order     = int(data.get('order', les.order))
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True})
        flash('Lesson updated!', 'success')
        return redirect(url_for('admin.lessons'))
    modules = Module.query.join(Track).order_by(Track.name, Module.order).all()
    return render_template('admin/lesson_form.html', lesson=les, modules=modules)


@admin_bp.route('/lessons/<int:lesson_id>/delete', methods=['POST'])
@admin_required
def delete_lesson(lesson_id):
    les = Lesson.query.get_or_404(lesson_id)
    db.session.delete(les); db.session.commit()
    if request.is_json:
        return jsonify({'success': True})
    flash('Lesson deleted.', 'info')
    return redirect(url_for('admin.lessons'))


# ── Articles ──────────────────────────────────────────────────────────────────

@admin_bp.route('/articles')
@admin_required
def articles():
    all_articles = Article.query.order_by(Article.created_at.desc()).all()
    return render_template('admin/articles.html', articles=all_articles)


@admin_bp.route('/articles/new', methods=['GET', 'POST'])
@admin_required
def new_article():
    if request.method == 'POST':
        data  = request.get_json() or request.form
        title = data.get('title', '').strip()
        slug  = slugify(title)
        base, counter = slug, 1
        while Article.query.filter_by(slug=slug).first():
            slug = f'{base}-{counter}'; counter += 1
        art = Article(
            title=title, slug=slug,
            summary=data.get('summary', ''),
            content=data.get('content', ''),
            author_id=current_user.id,
            is_featured=bool(data.get('is_featured'))
        )
        db.session.add(art); db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'id': art.id})
        flash('Article created!', 'success')
        return redirect(url_for('admin.articles'))
    return render_template('admin/article_form.html', article=None)


@admin_bp.route('/articles/<int:article_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_article(article_id):
    art = Article.query.get_or_404(article_id)
    if request.method == 'POST':
        data = request.get_json() or request.form
        art.title      = data.get('title', art.title).strip()
        art.summary    = data.get('summary', art.summary)
        art.content    = data.get('content', art.content)
        art.is_featured = bool(data.get('is_featured'))
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True})
        flash('Article updated!', 'success')
        return redirect(url_for('admin.articles'))
    return render_template('admin/article_form.html', article=art)


@admin_bp.route('/articles/<int:article_id>/delete', methods=['POST'])
@admin_required
def delete_article(article_id):
    art = Article.query.get_or_404(article_id)
    db.session.delete(art); db.session.commit()
    if request.is_json:
        return jsonify({'success': True})
    flash('Article deleted.', 'info')
    return redirect(url_for('admin.articles'))


# ── Users ─────────────────────────────────────────────────────────────────────

@admin_bp.route('/users')
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/<int:user_id>/toggle-role', methods=['POST'])
@admin_required
def toggle_user_role(user_id):
    user = User.query.get_or_404(user_id)
    user.role = 'admin' if user.role == 'student' else 'student'
    db.session.commit()
    if request.is_json:
        return jsonify({'success': True, 'new_role': user.role})
    flash(f'User role updated to {user.role}.', 'success')
    return redirect(url_for('admin.users'))
