#!/usr/bin/env python3
"""
CSImagine Terminal AI Trainer
Use this to develop and train your own AI through terminal commands!
"""

import json
import os
import sys

class AITrainer:
    def __init__(self):
        self.model_path = 'models/simple_ai.json'
        self.load_model()
    
    def load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {
                'keywords': {},
                'responses': {}
            }
    
    def save_model(self):
        with open(self.model_path, 'w') as f:
            json.dump(self.data, f, indent=2)
        print("💾 AI model saved!")
    
    def add_intent(self, intent_name, keywords, responses):
        """Add a new intent (category) to your AI"""
        if intent_name not in self.data['keywords']:
            self.data['keywords'][intent_name] = []
        self.data['keywords'][intent_name].extend(keywords)
        
        if intent_name not in self.data['responses']:
            self.data['responses'][intent_name] = []
        self.data['responses'][intent_name].extend(responses)
        
        self.save_model()
        print(f"✅ Intent '{intent_name}' added/updated!")
        print(f"   Keywords: {keywords}")
        print(f"   Responses: {responses}")
    
    def add_keyword(self, intent_name, keyword):
        """Add a keyword to an existing intent"""
        if intent_name not in self.data['keywords']:
            self.data['keywords'][intent_name] = []
        self.data['keywords'][intent_name].append(keyword)
        self.save_model()
        print(f"✅ Added keyword '{keyword}' to '{intent_name}'")
    
    def add_response(self, intent_name, response):
        """Add a response to an existing intent"""
        if intent_name not in self.data['responses']:
            self.data['responses'][intent_name] = []
        self.data['responses'][intent_name].append(response)
        self.save_model()
        print(f"✅ Added response to '{intent_name}': {response}")
    
    def list_intents(self):
        """Show all trained intents"""
        print("\n📚 Your AI's Knowledge:")
        print("-" * 40)
        for intent, keywords in self.data['keywords'].items():
            print(f"\n🌸 {intent.upper()}:")
            print(f"   Keywords: {', '.join(keywords)}")
            if intent in self.data['responses']:
                print(f"   Responses: {len(self.data['responses'][intent])} variations")
        print("-" * 40)
    
    def train_from_file(self, filename):
        """Bulk train from a text file"""
        if not os.path.exists(filename):
            print(f"❌ File {filename} not found!")
            return
        
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '|' in line:
                        intent, keywords, responses = line.split('|')
                        keywords_list = [k.strip() for k in keywords.split(',')]
                        responses_list = [r.strip() for r in responses.split(';')]
                        self.add_intent(intent.strip(), keywords_list, responses_list)
    
    def interactive_train(self):
        """Interactive training mode"""
        print("\n🌸 Interactive AI Training Mode 🌸")
        print("Commands:")
        print("  1 - Add new intent")
        print("  2 - Add keyword to intent")
        print("  3 - Add response to intent")
        print("  4 - List all intents")
        print("  5 - Test your AI")
        print("  0 - Exit")
        
        while True:
            choice = input("\n📝 Choose an option (0-5): ").strip()
            
            if choice == '1':
                intent = input("Intent name (e.g., 'weather', 'joke'): ")
                keywords = input("Keywords (comma-separated): ").split(',')
                responses = input("Responses (semicolon-separated): ").split(';')
                self.add_intent(intent, [k.strip() for k in keywords], [r.strip() for r in responses])
            
            elif choice == '2':
                self.list_intents()
                intent = input("Intent name: ")
                keyword = input("New keyword: ")
                self.add_keyword(intent, keyword)
            
            elif choice == '3':
                self.list_intents()
                intent = input("Intent name: ")
                response = input("New response: ")
                self.add_response(intent, response)
            
            elif choice == '4':
                self.list_intents()
            
            elif choice == '5':
                test_msg = input("Test message: ")
                self.test_ai(test_msg)
            
            elif choice == '0':
                break
    
    def test_ai(self, message):
        """Test how your AI responds to a message"""
        message_lower = message.lower()
        for intent, keywords in self.data['keywords'].items():
            if any(keyword in message_lower for keyword in keywords):
                if intent in self.data['responses']:
                    import random
                    response = random.choice(self.data['responses'][intent])
                    print(f"\n🤖 AI Response: {response}\n")
                    return
        print("\n🤖 AI Response: I'm still learning! Train me with new intents.\n")

def show_help():
    print("""
╔══════════════════════════════════════════════════════════╗
║        🌸 CSImagine AI Terminal Commands 🌸              ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  COMMANDS:                                               ║
║                                                          ║
║  python terminal_commands.py --train-interactive        ║
║      → Start interactive training mode                  ║
║                                                          ║
║  python terminal_commands.py --add-intent "greeting"    ║
║      --keywords "hello,hi,hey"                          ║
║      --responses "Hello!;Hi there!;Greetings!"         ║
║      → Add a new intent with keywords and responses     ║
║                                                          ║
║  python terminal_commands.py --add-keyword greeting hi  ║
║      → Add keyword 'hi' to greeting intent              ║
║                                                          ║
║  python terminal_commands.py --add-response greeting    ║
║      "Welcome, dreamer!"                                ║
║      → Add response to greeting intent                  ║
║                                                          ║
║  python terminal_commands.py --list                     ║
║      → List all trained intents                         ║
║                                                          ║
║  python terminal_commands.py --train-file training.txt  ║
║      → Bulk train from a file                           ║
║                                                          ║
║  python terminal_commands.py --test "hello dream"       ║
║      → Test your AI's response                          ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)

if __name__ == '__main__':
    trainer = AITrainer()
    
    if len(sys.argv) < 2:
        show_help()
    elif sys.argv[1] == '--train-interactive':
        trainer.interactive_train()
    elif sys.argv[1] == '--add-intent':
        intent = sys.argv[2] if len(sys.argv) > 2 else input("Intent name: ")
        keywords = []
        responses = []
        
        for i, arg in enumerate(sys.argv):
            if arg == '--keywords' and i+1 < len(sys.argv):
                keywords = sys.argv[i+1].split(',')
            if arg == '--responses' and i+1 < len(sys.argv):
                responses = sys.argv[i+1].split(';')
        
        if not keywords:
            keywords = input("Keywords (comma-separated): ").split(',')
        if not responses:
            responses = input("Responses (semicolon-separated): ").split(';')
        
        trainer.add_intent(intent, [k.strip() for k in keywords], [r.strip() for r in responses])
    elif sys.argv[1] == '--add-keyword':
        intent = sys.argv[2] if len(sys.argv) > 2 else input("Intent: ")
        keyword = sys.argv[3] if len(sys.argv) > 3 else input("Keyword: ")
        trainer.add_keyword(intent, keyword)
    elif sys.argv[1] == '--add-response':
        intent = sys.argv[2] if len(sys.argv) > 2 else input("Intent: ")
        response = sys.argv[3] if len(sys.argv) > 3 else input("Response: ")
        trainer.add_response(intent, response)
    elif sys.argv[1] == '--list':
        trainer.list_intents()
    elif sys.argv[1] == '--train-file':
        filename = sys.argv[2] if len(sys.argv) > 2 else input("File name: ")
        trainer.train_from_file(filename)
    elif sys.argv[1] == '--test':
        message = ' '.join(sys.argv[2:]) if len(sys.argv) > 2 else input("Test message: ")
        trainer.test_ai(message)
    else:
        show_help()