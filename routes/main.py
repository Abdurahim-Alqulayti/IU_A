from flask import Blueprint, render_template, redirect, url_for, abort
from flask_login import login_required, current_user
from models import Track, Module, Lesson, Article, Progress
from app import db

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def home():
    featured_tracks  = Track.query.filter_by(is_featured=True).limit(6).all()
    latest_articles  = Article.query.order_by(Article.created_at.desc()).limit(3).all()
    featured_articles = Article.query.filter_by(is_featured=True).limit(1).all()
    total_tracks     = Track.query.count()
    return render_template('index.html',
                           featured_tracks=featured_tracks,
                           latest_articles=latest_articles,
                           featured_articles=featured_articles,
                           total_tracks=total_tracks)


@main_bp.route('/tracks')
def tracks():
    all_tracks = Track.query.order_by(Track.name).all()
    return render_template('tracks.html', tracks=all_tracks)


@main_bp.route('/track/<slug>')
def track_detail(slug):
    track   = Track.query.filter_by(slug=slug).first_or_404()
    modules = track.modules.order_by(Module.order).all()

    user_progress = {}
    if current_user.is_authenticated:
        for mod in modules:
            p = Progress.query.filter_by(
                user_id=current_user.id, module_id=mod.id).first()
            user_progress[mod.id] = p.completion_percentage if p else 0

    return render_template('track_detail.html',
                           track=track,
                           modules=modules,
                           user_progress=user_progress)


@main_bp.route('/module/<int:module_id>')
def module_detail(module_id):
    module  = Module.query.get_or_404(module_id)
    lessons = module.lessons.order_by(Lesson.order).all()
    return render_template('module_detail.html', module=module, lessons=lessons)


@main_bp.route('/lesson/<int:lesson_id>')
@login_required
def lesson(lesson_id):
    lesson_obj = Lesson.query.get_or_404(lesson_id)
    module     = lesson_obj.module
    lessons    = module.lessons.order_by(Lesson.order).all()

    lesson_ids = [l.id for l in lessons]
    current_idx = lesson_ids.index(lesson_obj.id)
    prev_lesson = lessons[current_idx - 1] if current_idx > 0 else None
    next_lesson = lessons[current_idx + 1] if current_idx < len(lessons) - 1 else None

    # Auto-update progress
    total    = len(lessons)
    done_idx = current_idx + 1
    pct      = round((done_idx / total) * 100, 1) if total else 0

    progress = Progress.query.filter_by(
        user_id=current_user.id, module_id=module.id).first()
    if not progress:
        progress = Progress(user_id=current_user.id, module_id=module.id)
        db.session.add(progress)
    if pct > (progress.completion_percentage or 0):
        progress.completion_percentage = pct
        progress.last_lesson_id = lesson_obj.id
    db.session.commit()

    return render_template('lesson.html',
                           lesson=lesson_obj,
                           module=module,
                           lessons=lessons,
                           prev_lesson=prev_lesson,
                           next_lesson=next_lesson,
                           progress_pct=pct)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    progress_records = (Progress.query
                        .filter_by(user_id=current_user.id)
                        .join(Module)
                        .all())

    track_progress = {}
    for p in progress_records:
        mod   = p.module
        track = mod.track
        if track.id not in track_progress:
            track_progress[track.id] = {
                'track': track,
                'modules': [],
                'total_pct': 0
            }
        track_progress[track.id]['modules'].append({
            'module': mod,
            'pct': p.completion_percentage
        })

    for tid, data in track_progress.items():
        if data['modules']:
            data['total_pct'] = round(
                sum(m['pct'] for m in data['modules']) / len(data['modules']), 1)

    return render_template('dashboard.html',
                           track_progress=track_progress)


@main_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')


@main_bp.route('/article/<slug>')
def article(slug):
    art = Article.query.filter_by(slug=slug).first_or_404()
    return render_template('article.html', article=art)
