import os
import sys
import webbrowser
import threading
from app import app  # Assuming your Flask app instance is named 'app'

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000')

if __name__ == '__main__':
    # Only open browser in production (not when Flask reloader runs)
    if not os.environ.get("WERKZEUG_RUN_MAIN"):
        threading.Timer(1.5, open_browser).start()
    
    # Run the app
    app.run(host='127.0.0.1', port=5000, debug=False)