from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from models import Track, Module, Lesson, Progress
from app import db

api_bp = Blueprint('api', __name__)


@api_bp.route('/tracks')
def get_tracks():
    tracks = Track.query.order_by(Track.name).all()
    return jsonify([{
        'id': t.id, 'name': t.name, 'slug': t.slug,
        'description': t.description, 'icon': t.icon,
        'color': t.color, 'module_count': t.module_count
    } for t in tracks])


@api_bp.route('/track/<slug>/modules')
def get_modules(slug):
    track = Track.query.filter_by(slug=slug).first_or_404()
    modules = track.modules.order_by(Module.order).all()
    return jsonify([{
        'id': m.id, 'code': m.code, 'title': m.title,
        'description': m.description, 'order': m.order,
        'lesson_count': m.lesson_count
    } for m in modules])


@api_bp.route('/module/<int:module_id>/lessons')
def get_lessons(module_id):
    module  = Module.query.get_or_404(module_id)
    lessons = module.lessons.order_by(Lesson.order).all()
    return jsonify([{
        'id': l.id, 'title': l.title, 'order': l.order
    } for l in lessons])


@api_bp.route('/progress/update', methods=['POST'])
@login_required
def update_progress():
    from flask import request
    data      = request.get_json()
    module_id = data.get('module_id')
    lesson_id = data.get('lesson_id')
    module    = Module.query.get_or_404(module_id)
    lessons   = module.lessons.order_by(Lesson.order).all()
    total     = len(lessons)
    lesson_ids = [l.id for l in lessons]

    if lesson_id not in lesson_ids:
        return jsonify({'error': 'Invalid lesson'}), 400

    done_idx = lesson_ids.index(lesson_id) + 1
    pct      = round((done_idx / total) * 100, 1) if total else 0

    progress = Progress.query.filter_by(
        user_id=current_user.id, module_id=module_id).first()
    if not progress:
        progress = Progress(user_id=current_user.id, module_id=module_id)
        db.session.add(progress)
    if pct > (progress.completion_percentage or 0):
        progress.completion_percentage = pct
        progress.last_lesson_id = lesson_id
    db.session.commit()
    return jsonify({'success': True, 'completion_percentage': progress.completion_percentage})


@api_bp.route('/dashboard/stats')
@login_required
def dashboard_stats():
    records = Progress.query.filter_by(user_id=current_user.id).all()
    total_modules   = len(records)
    completed       = sum(1 for r in records if r.completion_percentage >= 100)
    avg_progress    = round(sum(r.completion_percentage for r in records) / total_modules, 1) \
                      if total_modules else 0
    return jsonify({
        'total_modules_started': total_modules,
        'modules_completed': completed,
        'average_progress': avg_progress
    })
