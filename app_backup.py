from flask import Flask, render_template, request, jsonify, send_file
from flask_socketio import SocketIO, emit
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

if __name__ == '__main__':
    print("🌸 CSImagine - Your Personal Dream AI 🌸")
    print("✨ Running on http://localhost:5000")
    print("📝 Use terminal_commands.py to train your AI!")
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Error running app: {e}")