import re, os, sys

# Read existing app.py
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add imports after existing ones
imports_add = '''
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, date
from functools import wraps
from PIL import Image
import stripe
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_demo')
'''

# Insert after the existing imports (find where socketio is imported)
content = content.replace('from flask_socketio import SocketIO, emit', 
                         'from flask_socketio import SocketIO, emit\n' + imports_add)

# Add database config after app.config['MAX_CONTENT_LENGTH']
db_line = "app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size"
new_db_config = '''app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data/users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['STRIPE_PUBLIC_KEY'] = os.getenv('STRIPE_PUBLIC_KEY', 'pk_test_demo')
'''
content = content.replace(db_line, new_db_config)

# Add database models after the DreamAI class (find the class end and insert)
# Find where dream_ai = DreamAI() is and insert models before it
model_code = '''
# ============ DATABASE MODELS ============
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    profile_photo = db.Column(db.String(200), default='/static/default-avatar.png')
    is_premium = db.Column(db.Boolean, default=False)
    premium_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship('Post', backref='author', lazy=True)
    activities = db.relationship('Activity', backref='user', lazy=True)
    download_counts = db.relationship('DownloadCount', backref='user', lazy=True)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(50))
    content = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(500))
    likes = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100))
    details = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class DownloadCount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    date = db.Column(db.Date, default=date.today)
    count = db.Column(db.Integer, default=0)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def premium_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Please login first'}), 401
        if not current_user.is_premium:
            return jsonify({'error': 'Premium subscription required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def check_download_limit():
    if current_user.is_premium:
        return True
    today = date.today()
    record = DownloadCount.query.filter_by(user_id=current_user.id, date=today).first()
    if not record:
        record = DownloadCount(user_id=current_user.id, date=today, count=0)
        db.session.add(record)
    if record.count >= 1:
        return False
    record.count += 1
    db.session.commit()
    return True

# Initialize DB
with app.app_context():
    db.create_all()
'''

# Insert before dream_ai = DreamAI()
content = content.replace('dream_ai = DreamAI()', model_code + '\ndream_ai = DreamAI()')

# Add user routes after the existing routes (find the hologram route end)
# We'll append at the end before if __name__ == '__main__'
routes_code = '''
# ============ USER AUTHENTICATION ROUTES ============

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 400
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        hashed = generate_password_hash(password)
        user = User(username=username, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()
        
        # Log activity
        activity = Activity(user_id=user.id, action='signup', details=f'Joined CSImagine')
        db.session.add(activity)
        db.session.commit()
        
        login_user(user)
        return jsonify({'success': True, 'username': user.username})
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            activity = Activity(user_id=user.id, action='login', details=f'Logged in')
            db.session.add(activity)
            db.session.commit()
            return jsonify({'success': True, 'username': user.username, 'is_premium': user.is_premium})
        return jsonify({'error': 'Invalid credentials'}), 401
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})

@app.route('/api/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        data = request.get_json()
        if 'profile_photo' in data:
            current_user.profile_photo = data['profile_photo']
            db.session.commit()
        return jsonify({'success': True})
    
    # GET - return user data
    activities = Activity.query.filter_by(user_id=current_user.id).order_by(Activity.timestamp.desc()).limit(20).all()
    user_posts = Post.query.filter_by(user_id=current_user.id).order_by(Post.created_at.desc()).all()
    return jsonify({
        'username': current_user.username,
        'email': current_user.email,
        'profile_photo': current_user.profile_photo,
        'is_premium': current_user.is_premium,
        'premium_until': current_user.premium_until.isoformat() if current_user.premium_until else None,
        'created_at': current_user.created_at.isoformat(),
        'activities': [{'action': a.action, 'details': a.details, 'timestamp': a.timestamp.isoformat()} for a in activities],
        'posts': [{'id': p.id, 'title': p.title, 'created_at': p.created_at.isoformat()} for p in user_posts]
    })

@app.route('/api/upload-profile-photo', methods=['POST'])
@login_required
def upload_profile_photo():
    if 'photo' not in request.files:
        return jsonify({'error': 'No file'}), 400
    file = request.files['photo']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    filename = f"profile_{current_user.id}_{datetime.now().timestamp()}.png"
    filepath = os.path.join('data/uploads', filename)
    img = Image.open(file)
    img.thumbnail((200, 200))
    img.save(filepath)
    current_user.profile_photo = f'/data/uploads/{filename}'
    db.session.commit()
    return jsonify({'success': True, 'url': current_user.profile_photo})

@app.route('/create-subscription-checkout', methods=['POST'])
@login_required
def create_checkout():
    if stripe.api_key == 'sk_test_demo':
        # Demo mode - just upgrade user
        current_user.is_premium = True
        current_user.premium_until = datetime.utcnow() + timedelta(days=30)
        db.session.commit()
        activity = Activity(user_id=current_user.id, action='subscription', details='Premium activated (demo mode)')
        db.session.add(activity)
        db.session.commit()
        return jsonify({'success': True, 'demo': True})
    
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': 'CSImagine Premium'},
                    'unit_amount': 499,
                },
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.host_url + 'profile?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.host_url + 'profile',
            metadata={'user_id': current_user.id}
        )
        return jsonify({'sessionId': checkout_session.id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/check-premium')
@login_required
def check_premium():
    if current_user.premium_until and current_user.premium_until < datetime.utcnow():
        current_user.is_premium = False
        db.session.commit()
    return jsonify({'is_premium': current_user.is_premium})

@app.route('/api/download-photo', methods=['POST'])
@login_required
def download_photo():
    if not check_download_limit():
        return jsonify({'error': 'Free limit reached (1 download/day). Subscribe to Premium for unlimited!'}), 403
    
    data = request.get_json()
    photo_data = data.get('photo_data')
    if not photo_data:
        return jsonify({'error': 'No photo data'}), 400
    
    # Decode and save
    import base64
    header, encoded = photo_data.split(',', 1)
    img_data = base64.b64decode(encoded)
    filename = f"download_{current_user.id}_{datetime.now().timestamp()}.png"
    filepath = os.path.join('data/uploads', filename)
    with open(filepath, 'wb') as f:
        f.write(img_data)
    
    activity = Activity(user_id=current_user.id, action='download', details=f'Downloaded photo from booth')
    db.session.add(activity)
    db.session.commit()
    
    return jsonify({'success': True, 'url': f'/data/uploads/{filename}'})
'''

# Insert before the final if __name__ block
content = content.replace('if __name__ == \'__main__\':', routes_code + '\nif __name__ == \'__main__\':')

# Write the updated app.py
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ app.py updated with user system and subscription features")
