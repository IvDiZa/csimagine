import os
from flask import Flask, render_template, request, jsonify, send_file
from flask_socketio import SocketIO, emit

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

import json
import os
import base64
import nltk
import random
from datetime import datetime
from werkzeug.utils import secure_filename

# Download NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except:
    pass

app = Flask(__name__)
app.config['SECRET_KEY'] = 'csimagine-local-ai'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['STRIPE_PUBLIC_KEY'] = os.getenv('STRIPE_PUBLIC_KEY', 'pk_test_demo')
socketio = SocketIO(app, cors_allowed_origins="*")

# Create uploads directory
UPLOAD_FOLDER = 'data/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Simple AI Response System
class DreamAI:
    def __init__(self):
        self.responses = {
            "greeting": ["🌸 Hello, dreamer! Welcome to CSImagine!", "✨ What magical dream brings you here?", "🌙 Welcome to your imagination playground!"],
            "hand": ["✋ Wave your hand and watch the magic!", "🖐️ I see you moving! The fairies are dancing!", "✨ Your hand movements create beautiful lanterns!"],
            "draw": ["🎨 Would you like to share a drawing?", "🖌️ Your artistic dreams are welcome here!", "🌈 Every drawing tells a story!"],
            "recipe": ["🍪 What enchanted recipe would you like to share?", "🍰 Baking with magic is the best!", "✨ Share your secret fairy recipe!"],
            "dream": ["🌙 Tell me about your dreams!", "💭 I love hearing about magical visions!", "✨ Dreams are the bridge to imagination!"],
            "magic": ["🔮 Abracadabra! What magic shall we create?", "✨ Your wish is my command!", "🪄 Every moment here is magical!"],
            "default": ["🌸 I'm your dream weaver! Share a drawing, recipe, or just wave your hand!", "✨ The fairies are listening! What would you like?", "🌙 Every question is a new adventure!"]
        }
        
        self.keywords = {
            "greeting": ["hello", "hi", "hey", "greetings", "good morning", "good afternoon"],
            "hand": ["hand", "wave", "gesture", "movement", "tracking"],
            "draw": ["draw", "art", "sketch", "painting", "create"],
            "recipe": ["recipe", "cook", "bake", "food", "ingredients"],
            "dream": ["dream", "imagine", "fantasy", "vision", "wish"],
            "magic": ["magic", "spell", "wizard", "fairy", "enchant"]
        }
    
    def get_response(self, message):
        message_lower = message.lower()
        
        # Check keywords
        for category, words in self.keywords.items():
            if any(word in message_lower for word in words):
                return random.choice(self.responses[category])
        
        return random.choice(self.responses["default"])
    
    def train(self, new_patterns):
        """Add new training data via terminal"""
        for pattern in new_patterns:
            if ':' in pattern:
                category, words = pattern.split(':', 1)
                category = category.strip()
                word_list = [w.strip() for w in words.split(',')]
                
                if category not in self.keywords:
                    self.keywords[category] = []
                self.keywords[category].extend(word_list)
                
                if category not in self.responses:
                    self.responses[category] = []
                
                print(f"✅ Trained AI on '{category}' with: {word_list}")
        
        # Save to file
        self.save_model()
    
    def add_response(self, category, response_text):
        """Add new response via terminal"""
        if category not in self.responses:
            self.responses[category] = []
        self.responses[category].append(response_text)
        print(f"✅ Added response to '{category}': {response_text}")
        self.save_model()
    
    def save_model(self):
        """Save with UTF-8 encoding"""
        try:
            os.makedirs('models', exist_ok=True)
            with open('models/simple_ai.json', 'w', encoding='utf-8') as f:
                json.dump({
                    'keywords': self.keywords,
                    'responses': self.responses
                }, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Error saving AI model: {e}")
    
    def load_model(self):
        """Load with UTF-8 encoding and BOM handling"""
        if os.path.exists('models/simple_ai.json'):
            try:
                with open('models/simple_ai.json', 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    self.keywords = data.get('keywords', self.keywords)
                    self.responses = data.get('responses', self.responses)
                print("✨ AI model loaded successfully!")
            except Exception as e:
                print(f"⚠️ Error loading AI model: {e}")

# Initialize AI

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

# Create tables
with app.app_context():
    db.create_all()

dream_ai = DreamAI()
dream_ai.load_model()

# Data storage
DATA_FILE = 'data/posts.json'
os.makedirs('data', exist_ok=True)
os.makedirs('models', exist_ok=True)

# Initialize posts file if doesn't exist
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f)

def load_posts():
    """Load posts with proper encoding handling"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8-sig') as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError):
        print("⚠️ Corrupted posts file, starting fresh")
        return []

def save_posts(posts):
    """Save posts with UTF-8 encoding"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(posts, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"⚠️ Error saving posts: {e}")

def save_image(image_data):
    """Save base64 image and return filename"""
    if not image_data or not image_data.startswith('data:image'):
        return None
    try:
        header, data = image_data.split(',', 1)
        image_bytes = base64.b64decode(data)
        filename = f"img_{datetime.now().timestamp()}.png"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, 'wb') as f:
            f.write(image_bytes)
        return f"/data/uploads/{filename}"
    except Exception as e:
        print(f"⚠️ Error saving image: {e}")
        return None

# ============ ALL ROUTES ============

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/learn')
def learn():
    return render_template('learn.html')

@app.route('/styler')
def styler():
    return render_template('styler.html')

@app.route('/photo-booth')
def photo_booth():
    return render_template('photo_booth.html')

@app.route('/video-effects')
def video_effects():
    return render_template('video_effects.html')

@app.route('/hologram')
def hologram():
    return render_template('hologram.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        user_msg = request.json.get('message', '')
        response = dream_ai.get_response(user_msg)
        return jsonify({'reply': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/posts', methods=['GET'])
def get_posts():
    try:
        posts = load_posts()
        return jsonify(posts)
    except Exception as e:
        print(f"Error getting posts: {e}")
        return jsonify([])

@app.route('/api/posts', methods=['POST'])
def add_post():
    try:
        new_post = request.json
        posts = load_posts()
        
        # Handle image upload
        image_data = new_post.get('image')
        if image_data:
            saved_path = save_image(image_data)
            new_post['image'] = saved_path
        else:
            new_post['image'] = None
        
        new_post['id'] = datetime.now().timestamp()
        new_post['created_at'] = datetime.now().isoformat()
        posts.insert(0, new_post)
        save_posts(posts)
        socketio.emit('new_post', new_post)
        return jsonify(new_post)
    except Exception as e:
        print(f"Error adding post: {e}")
        return jsonify({'error': str(e)}), 400

@app.route('/data/uploads/<filename>', methods=['GET'])
def get_upload(filename):
    try:
        filepath = os.path.join(UPLOAD_FOLDER, secure_filename(filename))
        if os.path.exists(filepath):
            return send_file(filepath)
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        print(f"⚠️ File error: {e}")
        return jsonify({'error': 'File not found'}), 404

@socketio.on('hand_move')
def hand_move(data):
    try:
        emit('animate', data, broadcast=True, include_self=False)
    except Exception as e:
        print(f"Socket error: {e}")

# ============ MAIN ============

@app.after_request
def add_security_headers(response):
    """Prevent source code viewing and add security headers"""
    response.headers['X-UA-Compatible'] = 'IE=Edge'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return response


# ============ USER AUTH ROUTES ============

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username exists'}), 400
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email exists'}), 400
        hashed = generate_password_hash(password)
        user = User(username=username, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()
        activity = Activity(user_id=user.id, action='signup', details='Joined CSImagine')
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
            activity = Activity(user_id=user.id, action='login', details='Logged in')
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

@app.route('/api/profile', methods=['GET'])
@login_required
def profile():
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
        current_user.is_premium = True
        current_user.premium_until = datetime.utcnow() + timedelta(days=30)
        db.session.commit()
        activity = Activity(user_id=current_user.id, action='subscription', details='Premium activated (demo)')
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
        return jsonify({'error': 'Free limit reached (1/day). Subscribe to Premium!'}), 403
    data = request.get_json()
    photo_data = data.get('photo_data')
    if not photo_data:
        return jsonify({'error': 'No photo data'}), 400
    import base64
    header, encoded = photo_data.split(',', 1)
    img_data = base64.b64decode(encoded)
    filename = f"download_{current_user.id}_{datetime.now().timestamp()}.png"
    filepath = os.path.join('data/uploads', filename)
    with open(filepath, 'wb') as f:
        f.write(img_data)
    activity = Activity(user_id=current_user.id, action='download', details='Downloaded photo')
    db.session.add(activity)
    db.session.commit()
    return jsonify({'success': True, 'url': f'/data/uploads/{filename}'})

if __name__ == '__main__':
    print("🌸 CSImagine - Your Personal Dream AI 🌸")
    print("✨ Running on http://localhost:5000")
    print("📝 Use terminal_commands.py to train your AI!")
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Error running app: {e}")