# ZabiSafe - Web-Based Cybersecurity Learning Platform
# Like TryHackMe but focused on understanding attacks and protection

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import random
import hashlib
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'zabisafe-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///zabisafe.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    score = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    xp = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    progress = db.relationship('Progress', backref='user', lazy=True)
    completions = db.relationship('RoomCompletion', backref='user', lazy=True)

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Beginner, Intermediate, Advanced
    points = db.Column(db.Integer, default=100)
    content = db.Column(db.Text, nullable=False)
    tasks = db.Column(db.Text, nullable=False)  # JSON string of tasks
    flag_format = db.Column(db.String(100), default="ZabiSafe{...}")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    completions = db.relationship('RoomCompletion', backref='room', lazy=True)

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    current_task = db.Column(db.Integer, default=0)
    attempts = db.Column(db.Integer, default=0)
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)

class RoomCompletion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)
    time_spent = db.Column(db.Integer, default=0)  # minutes
    flags_captured = db.Column(db.Integer, default=0)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    rooms = Room.query.order_by(Room.created_at.desc()).limit(10).all()
    return render_template('index.html', rooms=rooms)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    total_rooms = Room.query.count()
    completed_rooms = RoomCompletion.query.filter_by(user_id=current_user.id).count()
    recent_rooms = Room.query.order_by(Room.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         total_rooms=total_rooms, 
                         completed_rooms=completed_rooms,
                         recent_rooms=recent_rooms)

@app.route('/rooms')
def rooms():
    category = request.args.get('category', 'all')
    difficulty = request.args.get('difficulty', 'all')
    
    query = Room.query
    
    if category != 'all':
        query = query.filter_by(category=category)
    if difficulty != 'all':
        query = query.filter_by(difficulty=difficulty)
    
    rooms = query.order_by(Room.difficulty, Room.title).all()
    
    categories = ['Phishing', 'Malware', 'Web Security', 'Network', 'Social Engineering', 'Cryptography', 'Forensics']
    difficulties = ['Beginner', 'Intermediate', 'Advanced']
    
    return render_template('rooms.html', rooms=rooms, categories=categories, 
                         difficulties=difficulties, selected_category=category,
                         selected_difficulty=difficulty)

@app.route('/room/<int:room_id>')
@login_required
def room(room_id):
    room = Room.query.get_or_404(room_id)
    
    # Get or create user progress
    progress = Progress.query.filter_by(user_id=current_user.id, room_id=room_id).first()
    if not progress:
        progress = Progress(user_id=current_user.id, room_id=room_id)
        db.session.add(progress)
        db.session.commit()
    
    import json
    tasks = json.loads(room.tasks)
    
    return render_template('room.html', room=room, tasks=tasks, progress=progress)

@app.route('/room/<int:room_id>/submit_flag', methods=['POST'])
@login_required
def submit_flag(room_id):
    room = Room.query.get_or_404(room_id)
    flag = request.form.get('flag', '').strip()
    task_id = int(request.form.get('task_id', 0))
    
    import json
    tasks = json.loads(room.tasks)
    
    if task_id >= len(tasks):
        return jsonify({'success': False, 'message': 'Invalid task'})
    
    task = tasks[task_id]
    
    # Check if flag is correct (case-insensitive)
    if flag.lower() == task['answer'].lower():
        # Update progress
        progress = Progress.query.filter_by(user_id=current_user.id, room_id=room_id).first()
        if progress:
            progress.current_task = task_id + 1
            progress.attempts += 1
            
            # Check if all tasks completed
            if progress.current_task >= len(tasks):
                progress.completed = True
                
                # Create completion record
                completion = RoomCompletion.query.filter_by(
                    user_id=current_user.id, room_id=room_id
                ).first()
                
                if not completion:
                    completion = RoomCompletion(
                        user_id=current_user.id,
                        room_id=room_id,
                        flags_captured=len(tasks)
                    )
                    db.session.add(completion)
                    
                    # Award points
                    current_user.score += room.points
                    current_user.xp += room.points * 10
                    
                    # Level up calculation
                    new_level = max(1, current_user.xp // 500)
                    if new_level > current_user.level:
                        current_user.level = new_level
                        flash(f'🎉 Level Up! You are now level {new_level}!', 'success')
            
            db.session.commit()
            
            if progress.completed:
                return jsonify({
                    'success': True, 
                    'message': 'Flag correct! Room completed!',
                    'completed': True,
                    'points': room.points
                })
            else:
                return jsonify({
                    'success': True, 
                    'message': f'Flag correct! Task {task_id + 2}/{len(tasks)} unlocked.',
                    'completed': False
                })
    else:
        # Wrong flag
        progress = Progress.query.filter_by(user_id=current_user.id, room_id=room_id).first()
        if progress:
            progress.attempts += 1
            db.session.commit()
        
        return jsonify({
            'success': False, 
            'message': 'Incorrect flag. Try again!'
        })

@app.route('/leaderboard')
def leaderboard():
    users = User.query.order_by(User.score.desc(), User.xp.desc()).limit(50).all()
    return render_template('leaderboard.html', users=users)

@app.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    completions = RoomCompletion.query.filter_by(user_id=user.id).all()
    completed_room_ids = [c.room_id for c in completions]
    completed_rooms = Room.query.filter(Room.id.in_(completed_room_ids)).all()
    
    return render_template('profile.html', user=user, completed_rooms=completed_rooms)

# Admin routes for creating rooms
@app.route('/admin/create_room', methods=['GET', 'POST'])
@login_required
def create_room():
    # In production, check if user is admin
    if request.method == 'POST':
        room = Room(
            title=request.form.get('title'),
            description=request.form.get('description'),
            category=request.form.get('category'),
            difficulty=request.form.get('difficulty'),
            points=int(request.form.get('points', 100)),
            content=request.form.get('content'),
            tasks=request.form.get('tasks'),  # Should be JSON string
            flag_format=request.form.get('flag_format', 'ZabiSafe{...}')
        )
        db.session.add(room)
        db.session.commit()
        flash('Room created successfully!', 'success')
        return redirect(url_for('rooms'))
    
    return render_template('create_room.html')

# Initialize database with sample rooms
def init_db():
    with app.app_context():
        db.create_all()
        
        # Check if we already have rooms
        if Room.query.count() > 0:
            return
        
        # Sample rooms
        rooms_data = [
            {
                'title': 'Introduction to Phishing',
                'description': 'Learn how phishing attacks work and how to identify them',
                'category': 'Phishing',
                'difficulty': 'Beginner',
                'points': 100,
                'content': '''
# Introduction to Phishing

Phishing is a cyber attack where attackers impersonate legitimate entities to steal sensitive information.

## What You'll Learn
- How phishing emails are crafted
- Common red flags in phishing attempts
- How to verify suspicious emails
- Protection techniques

## Real-World Impact
In 2023, phishing attacks increased by 61%, costing businesses $4.9 billion annually.
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "Identify the Sender",
        "description": "Look at this email address: support@paypa1-security.com. What's wrong?",
        "hint": "Check the domain name carefully",
        "answer": "typosquatting"
    },
    {
        "id": 2,
        "title": "Find the Red Flag",
        "description": "The email says 'Your account will be suspended in 24 hours!' What tactic is this?",
        "hint": "It creates panic",
        "answer": "urgency"
    },
    {
        "id": 3,
        "title": "Spot the Fake Link",
        "description": "Hover over the link shows: https://secure-login-paypal.xyz/verify. Is this legitimate?",
        "hint": "PayPal's real domain is paypal.com",
        "answer": "no"
    }
]'''
            },
            {
                'title': 'Password Cracking Basics',
                'description': 'Understand how attackers crack passwords and how to create uncrackable ones',
                'category': 'Cryptography',
                'difficulty': 'Beginner',
                'points': 150,
                'content': '''
# Password Cracking Basics

Attackers use various techniques to crack passwords. Understanding these helps you create stronger passwords.

## Attack Methods
- Brute Force: Trying every combination
- Dictionary Attack: Using common words
- Rainbow Tables: Pre-computed hash tables
- Credential Stuffing: Reusing breached passwords

## Creating Strong Passwords
- Use 12+ characters
- Mix uppercase, lowercase, numbers, symbols
- Avoid dictionary words
- Use unique passwords for each account
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "Decode Base64",
        "description": "Decode this: UGFzc3dvcmQxMjM=",
        "hint": "Base64 is encoding, not encryption",
        "answer": "Password123"
    },
    {
        "id": 2,
        "title": "Crack Caesar Cipher",
        "description": "Decrypt: KHOOR ZRUOG (shift +3)",
        "hint": "Shift each letter back by 3",
        "answer": "HELLO WORLD"
    },
    {
        "id": 3,
        "title": "Hash Recognition",
        "description": "What algorithm produces: 5f4dcc3b5aa765d61d8327deb882cf99",
        "hint": "Common weak hash, 32 hex characters",
        "answer": "MD5"
    }
]'''
            },
            {
                'title': 'SQL Injection Fundamentals',
                'description': 'Learn how SQL injection works and how to prevent it',
                'category': 'Web Security',
                'difficulty': 'Intermediate',
                'points': 200,
                'content': '''
# SQL Injection Fundamentals

SQL Injection occurs when user input is directly concatenated into SQL queries without validation.

## The Vulnerability
```sql
-- Vulnerable code
query = "SELECT * FROM users WHERE username = '" + user_input + "'"
```

## Exploitation
Attacker enters: `admin' OR '1'='1`
Result: Returns all users

## Prevention
- Use parameterized queries
- Input validation
- Least privilege database access
- Web Application Firewalls
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "Bypass Login",
        "description": "Enter SQL to bypass login (format: admin' --)",
        "hint": "Comment out the rest of the query",
        "answer": "admin' --"
    },
    {
        "id": 2,
        "title": "Extract Table Names",
        "description": "What UNION SELECT payload shows table names?",
        "hint": "information_schema.tables",
        "answer": "UNION SELECT table_name FROM information_schema.tables"
    },
    {
        "id": 3,
        "title": "Prevention Method",
        "description": "What's the best way to prevent SQL injection?",
        "hint": "Don't concatenate strings",
        "answer": "parameterized queries"
    }
]'''
            },
            {
                'title': 'Wi-Fi Hacking',
                'description': 'Understand Wi-Fi security weaknesses and how to protect your network',
                'category': 'Network',
                'difficulty': 'Intermediate',
                'points': 250,
                'content': '''
# Wi-Fi Security & Attacks

Wi-Fi networks have several vulnerabilities that attackers exploit.

## Common Attacks
- Evil Twin: Rogue access point
- Deauthentication: Disconnect clients
- WPS PIN Attack: Exploit WPS feature
- Handshake Capture: Crack WPA2 passwords

## Protection
- Use WPA3 if available
- Strong pre-shared keys (20+ chars)
- Disable WPS
- Hide SSID (limited value)
- MAC filtering (can be bypassed)
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "Capture Handshake",
        "description": "What command captures WPA handshake?",
        "hint": "airodump-ng tool",
        "answer": "airodump-ng"
    },
    {
        "id": 2,
        "title": "Deauth Attack",
        "description": "Command to deauthenticate clients? (tool name)",
        "hint": "aireplay-ng with --deauth",
        "answer": "aireplay-ng"
    },
    {
        "id": 3,
        "title": "Best Protection",
        "description": "What's the strongest Wi-Fi encryption?",
        "hint": "Latest standard",
        "answer": "WPA3"
    }
]'''
            },
            {
                'title': 'Social Engineering',
                'description': 'Learn psychological manipulation tactics used by attackers',
                'category': 'Social Engineering',
                'difficulty': 'Beginner',
                'points': 100,
                'content': '''
# Social Engineering

Social engineering exploits human psychology rather than technical vulnerabilities.

## Common Tactics
- Urgency: "Act now or lose access"
- Authority: Posing as IT/boss/police
- Likability: Being friendly to gain trust
- Scarcity: "Limited time offer"
- Social Proof: "Everyone else is doing it"

## Defense
- Verify identity independently
- Don't trust caller ID
- Never give passwords over phone
- Report suspicious contacts
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "Identify Tactic",
        "description": "Caller says 'Your account will be locked in 5 minutes!' What tactic?",
        "hint": "Creates time pressure",
        "answer": "urgency"
    },
    {
        "id": 2,
        "title": "Authority Impersonation",
        "description": "Someone calls claiming to be from 'Microsoft Support'. Legitimate?",
        "hint": "Microsoft doesn't call customers",
        "answer": "no"
    },
    {
        "id": 3,
        "title": "Proper Response",
        "description": "What should you do if IT calls asking for password?",
        "hint": "End the call",
        "answer": "hang up"
    }
]'''
            },
            {
                'title': 'Malware Analysis Basics',
                'description': 'Learn how malware works and how analysts reverse engineer it',
                'category': 'Malware',
                'difficulty': 'Advanced',
                'points': 300,
                'content': '''
# Malware Analysis

Understanding malware behavior through static and dynamic analysis.

## Types of Malware
- Virus: Attaches to programs
- Worm: Self-replicating network spread
- Trojan: Disguised as legitimate
- Ransomware: Encrypts files for ransom
- Spyware: Secretly monitors activity
- Rootkit: Provides privileged access

## Analysis Techniques
- Static: Examining code without execution
- Dynamic: Running in sandboxed environment
- Behavioral: Monitoring system changes
- Memory Forensics: Analyzing RAM dumps
''',
                'tasks': '''[
    {
        "id": 1,
        "title": "File Signature",
        "description": "What does 'MZ' at start of file indicate?",
        "hint": "Executable format",
        "answer": "PE executable"
    },
    {
        "id": 2,
        "title": "Persistence Mechanism",
        "description": "Where does malware commonly add itself for persistence?",
        "hint": "Windows startup location",
        "answer": "registry run key"
    },
    {
        "id": 3,
        "title": "C2 Communication",
        "description": "What does C2 stand for in malware context?",
        "hint": "Attacker control server",
        "answer": "command and control"
    }
]'''
            }
        ]
        
        for room_data in rooms_data:
            room = Room(**room_data)
            db.session.add(room)
        
        db.session.commit()
        print("Database initialized with sample rooms!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
