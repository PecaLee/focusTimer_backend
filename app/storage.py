import csv
import os
from datetime import datetime, timezone

# We will store the CSVs in a data folder inside the app directory
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
SUBJECTS_FILE = os.path.join(DATA_DIR, 'subjects.csv')
SESSIONS_FILE = os.path.join(DATA_DIR, 'sessions.csv')

def _ensure_file_exists(filepath, headers):
    if not os.path.exists(filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)

def init_storage():
    _ensure_file_exists(SUBJECTS_FILE, ['id', 'name'])
    _ensure_file_exists(SESSIONS_FILE, ['id', 'subject_id', 'duration', 'created_at'])

# --- Subjects ---
def get_all_subjects():
    init_storage()
    subjects = []
    with open(SUBJECTS_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            subjects.append({
                'id': int(row['id']),
                'name': row['name']
            })
    return subjects

def add_subject(name):
    init_storage()
    subjects = get_all_subjects()
    new_id = 1 if not subjects else max(s['id'] for s in subjects) + 1
    
    with open(SUBJECTS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([new_id, name])
        
    return {'id': new_id, 'name': name}

def delete_subject(subject_id):
    init_storage()
    subjects = get_all_subjects()
    filtered = [s for s in subjects if s['id'] != subject_id]
    
    with open(SUBJECTS_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'name'])
        for s in filtered:
            writer.writerow([s['id'], s['name']])

# --- Sessions ---
def get_all_sessions():
    init_storage()
    sessions = []
    subjects_map = {s['id']: s['name'] for s in get_all_subjects()}
    
    with open(SESSIONS_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sub_id = int(row['subject_id'])
            sessions.append({
                'id': int(row['id']),
                'subject_id': sub_id,
                'subject_name': subjects_map.get(sub_id, 'Unknown'),
                'duration': int(row['duration']),
                'created_at': row['created_at']
            })
    return sessions

def add_session(subject_id, duration):
    init_storage()
    sessions = get_all_sessions()
    new_id = 1 if not sessions else max(s['id'] for s in sessions) + 1
    created_at = datetime.now(timezone.utc).isoformat()
    
    with open(SESSIONS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([new_id, subject_id, duration, created_at])
        
    # Return constructed object
    subjects_map = {s['id']: s['name'] for s in get_all_subjects()}
    return {
        'id': new_id,
        'subject_id': subject_id,
        'subject_name': subjects_map.get(subject_id, 'Unknown'),
        'duration': duration,
        'created_at': created_at
    }

def delete_session(session_id):
    init_storage()
    sessions = get_all_sessions()
    filtered = [s for s in sessions if s['id'] != session_id]
    
    with open(SESSIONS_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'subject_id', 'duration', 'created_at'])
        for s in filtered:
            writer.writerow([s['id'], s['subject_id'], s['duration'], s['created_at']])
