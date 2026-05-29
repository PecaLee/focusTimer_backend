from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta, timezone
from app import storage

api_bp = Blueprint('api', __name__)

@api_bp.route('/subjects', methods=['GET'])
def get_subjects():
    subjects = storage.get_all_subjects()
    return jsonify(subjects)

@api_bp.route('/subjects', methods=['POST'])
def create_subject():
    data = request.json
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    new_subject = storage.add_subject(data['name'])
    return jsonify(new_subject), 201

@api_bp.route('/subjects/<int:id>', methods=['DELETE'])
def delete_subject(id):
    storage.delete_subject(id)
    return jsonify({'success': True})

@api_bp.route('/sessions', methods=['GET'])
def get_sessions():
    subject_id = request.args.get('subject_id')
    time_range = request.args.get('range') # 'week', 'month', 'all'
    
    sessions = storage.get_all_sessions()
    
    if subject_id:
        sessions = [s for s in sessions if s['subject_id'] == int(subject_id)]
        
    if time_range and time_range != 'all':
        now = datetime.now(timezone.utc)
        filtered = []
        for s in sessions:
            dt = datetime.fromisoformat(s['created_at'])
            if time_range == 'week':
                if (now - dt).days <= 7:
                    filtered.append(s)
            elif time_range == 'month':
                if (now - dt).days <= 30:
                    filtered.append(s)
        sessions = filtered
            
    # Order by newest first
    sessions.sort(key=lambda x: x['created_at'], reverse=True)
    return jsonify(sessions)

@api_bp.route('/sessions', methods=['POST'])
def create_session():
    data = request.json
    if not data or not data.get('subject_id') or not data.get('duration'):
        return jsonify({'error': 'subject_id and duration are required'}), 400
        
    new_session = storage.add_session(int(data['subject_id']), int(data['duration']))
    return jsonify(new_session), 201

@api_bp.route('/sessions/<int:id>', methods=['DELETE'])
def delete_session(id):
    storage.delete_session(id)
    return jsonify({'success': True})

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    now = datetime.now(timezone.utc)
    all_sessions = storage.get_all_sessions()
    all_sessions.sort(key=lambda x: x['created_at'], reverse=True)
    
    # Calculate streak (consecutive days of sessions)
    dates_with_sessions = set(datetime.fromisoformat(s['created_at']).date() for s in all_sessions)
    streak = 0
    current_date = now.date()
    
    if current_date in dates_with_sessions or (current_date - timedelta(days=1)) in dates_with_sessions:
        check_date = current_date
        if current_date not in dates_with_sessions:
            check_date = current_date - timedelta(days=1)
            
        while check_date in dates_with_sessions:
            streak += 1
            check_date -= timedelta(days=1)
            
    # Total hours
    total_minutes = sum(s['duration'] for s in all_sessions)
    total_hours = total_minutes / 60.0
    
    # Sessions this week
    week_ago = now - timedelta(days=7)
    sessions_this_week = sum(1 for s in all_sessions if datetime.fromisoformat(s['created_at']) >= week_ago)
    
    # By subject
    by_subject_data = []
    subjects = storage.get_all_subjects()
    for sub in subjects:
        sub_minutes = sum(s['duration'] for s in all_sessions if s['subject_id'] == sub['id'])
        if sub_minutes > 0:
            by_subject_data.append({"name": sub['name'], "minutes": sub_minutes})
            
    # By weekday
    by_weekday = {"Mon": 0, "Tue": 0, "Wed": 0, "Thu": 0, "Fri": 0, "Sat": 0, "Sun": 0}
    days_map = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
    
    for s in all_sessions:
        dt = datetime.fromisoformat(s['created_at'])
        day_str = days_map[dt.weekday()]
        by_weekday[day_str] += s['duration']
        
    return jsonify({
        "streak": streak,
        "total_hours": round(total_hours, 1),
        "sessions_this_week": sessions_this_week,
        "by_subject": by_subject_data,
        "by_weekday": by_weekday
    })
