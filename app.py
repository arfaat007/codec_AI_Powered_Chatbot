from flask import Flask, request, jsonify, render_template
import sqlite3
import nltk
import logging
from datetime import datetime
import random
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import torch, but handle if it's not available
try:
    import torch
    TORCH_AVAILABLE = True
except (ImportError, OSError) as e:
    TORCH_AVAILABLE = False
    logger.warning(f"PyTorch not available: {e}. Some features may be limited.")

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')

# Create database connection
def get_db_connection():
    conn = sqlite3.connect('chatbot.db')
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database
def init_db():
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS conversations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id TEXT NOT NULL,
                        user_message TEXT NOT NULL,
                        bot_response TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS faqs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        question TEXT NOT NULL,
                        answer TEXT NOT NULL,
                        category TEXT
                    )''')
    conn.commit()
    conn.close()
    
    # Insert sample FAQs if table is empty
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) FROM faqs').fetchone()[0]
    if count == 0:
        sample_faqs = [
            ("What are your hours of operation?", "We are open from 9 AM to 6 PM, Monday to Friday.", "General"),
            ("How can I reset my password?", "You can reset your password by clicking on the 'Forgot Password' link on the login page.", "Account"),
            ("What payment methods do you accept?", "We accept all major credit cards, PayPal, and bank transfers.", "Payment"),
            ("How do I contact customer support?", "You can reach our customer support team at support@example.com or call us at 1-800-123-4567.", "Support"),
            ("Where can I find my order history?", "You can view your order history in the 'My Account' section of our website.", "Account")
        ]
        for question, answer, category in sample_faqs:
            conn.execute('INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)',
                         (question, answer, category))
        conn.commit()
    conn.close()

# Preprocess text for better matching
def preprocess_text(text):
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    
    # Convert to lowercase
    text = text.lower()
    
    # Tokenize
    tokens = word_tokenize(text)
    
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    filtered_tokens = [word for word in tokens if word.isalnum() and word not in stop_words]
    
    return ' '.join(filtered_tokens)

# Find FAQ match using keyword matching
def find_faq_match(user_message):
    conn = get_db_connection()
    faqs = conn.execute('SELECT * FROM faqs').fetchall()
    conn.close()
    
    processed_user_message = preprocess_text(user_message)
    user_words = set(processed_user_message.split())
    
    best_match = None
    best_score = 0
    
    for faq in faqs:
        processed_question = preprocess_text(faq['question'])
        question_words = set(processed_question.split())
        
        # Calculate similarity score based on common words
        if len(question_words) > 0:
            score = len(user_words.intersection(question_words)) / len(question_words)
            if score > best_score and score > 0.3:  # Threshold for matching
                best_score = score
                best_match = faq
    
    return best_match['answer'] if best_match else None

# Generate response using enhanced rule-based approach
def generate_response(user_message):
    # Try to find FAQ match first
    faq_response = find_faq_match(user_message)
    if faq_response:
        return faq_response
    
    # Convert to lowercase for easier matching
    user_message = user_message.lower().strip()
    
    # Enhanced rule-based responses with context awareness
    if re.search(r'\b(hello|hi|hey|greetings)\b', user_message):
        greetings = [
            "Hello! How can I help you today?",
            "Hi there! What can I do for you?",
            "Greetings! How may I assist you?",
            "Hey! Nice to see you here. How can I help?"
        ]
        return random.choice(greetings)
    
    elif re.search(r'\b(thank|thanks)\b', user_message):
        thanks_responses = [
            "You're welcome! Is there anything else I can help you with?",
            "Happy to help! Do you have any other questions?",
            "You're very welcome! Feel free to ask if you need anything else.",
            "Glad I could assist! What else would you like to know?"
        ]
        return random.choice(thanks_responses)
    
    elif re.search(r'\b(bye|goodbye|see you|farewell)\b', user_message):
        goodbye_responses = [
            "Goodbye! Have a wonderful day!",
            "See you later! Take care!",
            "Farewell! Feel free to come back if you have more questions.",
            "Bye! Hope I was able to help you today!"
        ]
        return random.choice(goodbye_responses)
    
    elif re.search(r'\b(help|support|assist)\b', user_message):
        return "I'm here to help! You can ask me questions about our services, products, hours of operation, or anything else you'd like to know. I can also help with account-related queries, payment information, and general support."
    
    elif re.search(r'\b(name|who are you)\b', user_message):
        return "I'm your AI assistant, here to help you with any questions you might have. You can ask me about our services, products, or any other information you need!"
    
    elif re.search(r'\b(hours|time|when|open|close)\b', user_message):
        return "We are open from 9 AM to 6 PM, Monday to Friday. If you need assistance outside these hours, you can leave a message and we'll get back to you as soon as possible."
    
    elif re.search(r'\b(payment|pay|credit card|paypal|money)\b', user_message):
        return "We accept all major credit cards (Visa, Mastercard, American Express), PayPal, and bank transfers. All payments are securely processed and your information is protected."
    
    elif re.search(r'\b(contact|phone|email|call|reach)\b', user_message):
        return "You can reach our customer support team at support@example.com or call us at 1-800-123-4567. Our support hours are Monday to Friday, 9 AM to 6 PM."
    
    elif re.search(r'\b(account|login|password|username|sign in)\b', user_message):
        return "To access your account, visit our login page and enter your username and password. If you've forgotten your password, you can reset it by clicking on the 'Forgot Password' link."
    
    elif re.search(r'\b(order|purchase|buy|shop)\b', user_message):
        return "You can place an order through our website or mobile app. Simply browse our products, add items to your cart, and proceed to checkout. If you need help with your order, I'm here to assist!"
    
    elif re.search(r'\b(refund|return|exchange)\b', user_message):
        return "We offer a 30-day return policy on most items. To initiate a return or exchange, please contact our support team with your order number and reason for return. We'll guide you through the process."
    
    elif re.search(r'\b(shipping|delivery|ship|deliver)\b', user_message):
        return "We offer standard shipping (3-5 business days) and express shipping (1-2 business days). Shipping costs vary based on location and order size. Free shipping is available on orders over $50."
    
    elif re.search(r'\b(website|online|browse|products)\b', user_message):
        return "You can browse our products and services on our website. We regularly update our catalog with new items and special offers. Don't forget to check our promotions page for current deals!"
    
    elif re.search(r'\b(weather|temperature)\b', user_message):
        return "I don't have access to real-time weather information, but I recommend checking a weather service like Weather.com for the most accurate forecast in your area."
    
    elif re.search(r'\b(joke|funny|humor)\b', user_message):
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "What do you call a fake noodle? An impasta!",
            "Why did the scarecrow win an award? Because he was outstanding in his field!",
            "How does a penguin build its house? Igloos it together!"
        ]
        return random.choice(jokes) + " 😊"
    
    elif re.search(r'\b(how are you|how do you do)\b', user_message):
        responses = [
            "I'm doing great, thank you for asking! How can I assist you today?",
            "I'm here and ready to help! What can I do for you?",
            "I'm functioning optimally! How may I be of service?"
        ]
        return random.choice(responses)
    
    # More contextual responses based on question patterns
    elif user_message.endswith('?'):
        question_responses = [
            "That's a great question! Let me think about that...",
            "I'll do my best to help you with that.",
            "Interesting question! Here's what I can tell you...",
            "Thanks for asking! Let me provide some information on that."
        ]
        # Try to match the question type
        if re.search(r'\b(what|how|why|when|where|which)\b', user_message):
            return random.choice(question_responses) + " Based on my knowledge, I'd say that depends on several factors. Could you provide more details about your specific situation?"
        else:
            return random.choice(question_responses) + " I'd be happy to help, but I might need more information to give you the best answer."
    
    # Fallback responses for general conversation
    elif re.search(r'\b(good|great|fine|okay|nice)\b', user_message):
        return "That's wonderful to hear! Is there anything I can help you with today?"
    
    elif re.search(r'\b(bad|sad|terrible|awful)\b', user_message):
        return "I'm sorry to hear that. Is there something specific I can help you with to make things better?"
    
    elif len(user_message) < 10:
        short_responses = [
            "Could you tell me more about that?",
            "I'd like to help. Can you provide more details?",
            "That's interesting. Could you elaborate a bit?",
            "I'm here to assist. Could you give me a bit more information?"
        ]
        return random.choice(short_responses)
    
    else:
        # General fallback with contextual awareness
        general_responses = [
            "I understand you're asking about '" + user_message[:20] + "...'. While I don't have specific information on that topic, I can help with our services, products, account management, and general support questions.",
            "Thanks for your message. For the best assistance with '" + user_message[:20] + "...', I recommend contacting our support team directly at support@example.com or 1-800-123-4567.",
            "I appreciate your question about '" + user_message[:20] + "...'. I'm designed to help with common customer service inquiries. Is there something specific about our services I can assist you with?",
            "That's an interesting point about '" + user_message[:20] + "...'. While I can't address that directly, I'm happy to help with account management, orders, payments, and other services we offer."
        ]
        return random.choice(general_responses)

# Save conversation to database
def save_conversation(user_id, user_message, bot_response):
    try:
        conn = get_db_connection()
        conn.execute('INSERT INTO conversations (user_id, user_message, bot_response) VALUES (?, ?, ?)',
                     (user_id, user_message, bot_response))
        conn.commit()
        conn.close()
        logger.info(f"Conversation saved for user {user_id}")
    except Exception as e:
        logger.error(f"Error saving conversation: {str(e)}")

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        user_id = data.get('user_id', 'anonymous')
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Generate bot response
        bot_response = generate_response(user_message)
        
        # Save conversation
        save_conversation(user_id, user_message, bot_response)
        
        return jsonify({
            'user_message': user_message,
            'bot_response': bot_response,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/history/<user_id>')
def history(user_id):
    try:
        conn = get_db_connection()
        conversations = conn.execute(
            'SELECT * FROM conversations WHERE user_id = ? ORDER BY timestamp DESC LIMIT 50',
            (user_id,)
        ).fetchall()
        conn.close()
        
        return jsonify([dict(row) for row in conversations])
    except Exception as e:
        logger.error(f"Error fetching history: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/faqs')
def get_faqs():
    try:
        conn = get_db_connection()
        faqs = conn.execute('SELECT * FROM faqs ORDER BY category, question').fetchall()
        conn.close()
        
        # Group FAQs by category
        faq_dict = {}
        for faq in faqs:
            category = faq['category'] if faq['category'] else 'General'
            if category not in faq_dict:
                faq_dict[category] = []
            faq_dict[category].append({
                'id': faq['id'],
                'question': faq['question'],
                'answer': faq['answer']
            })
        
        return jsonify(faq_dict)
    except Exception as e:
        logger.error(f"Error fetching FAQs: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)