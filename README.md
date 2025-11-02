# AI-Powered Chatbot

An intelligent chatbot using Natural Language Processing (NLP) for customer support or FAQs.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

- Python 3.8 or higher
- pip (Python package installer)

If you don't have Python installed, download it from [python.org](https://www.python.org/downloads/).

## Technologies Used

- **Python**: Core programming language
- **Flask**: Web framework for the backend
- **Transformers (Hugging Face)**: Pre-trained models for natural language processing
- **NLTK**: Natural Language Toolkit for text preprocessing
- **SQLite**: Lightweight database for storing conversations and FAQs
- **HTML/CSS/JavaScript**: Frontend interface

## Features

- Contextual responses using transformer models
- FAQ matching system for common questions
- Conversation history logging
- User-friendly web interface
- Responsive design for mobile and desktop

## Installation

1. Clone or download the repository:
   ```
   git clone <repository-url>
   cd aichatbox
   ```
   Or if you don't have git, simply download and extract the project files.

2. Create a virtual environment (recommended):
   ```
   python -m venv venv
   ```
   
   On Windows:
   ```
   venv\Scripts\activate
   ```
   
   On macOS and Linux:
   ```
   source venv/bin/activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Download NLTK data (this will happen automatically on first run, but you can do it manually):
   ```
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

## Usage

1. Start the Flask application:
   ```
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

3. Start chatting with the AI-powered chatbot!

## Windows Users

For Windows users, you can use the provided batch files:

1. Run `setup.bat` to set up the virtual environment and install dependencies
2. Run `start.bat` to start the application

Note: You may need to run these files as administrator if you encounter permission issues.

## API Endpoints

- `GET /` - Serve the chatbot interface
- `POST /chat` - Send a message and receive a response
- `GET /history/<user_id>` - Retrieve conversation history for a user
- `GET /faqs` - Retrieve all FAQs grouped by category

## Database Structure

The application uses SQLite with two main tables:

1. **conversations**: Stores all user-bot interactions
   - id: Primary key
   - user_id: Identifier for the user
   - user_message: The message sent by the user
   - bot_response: The response from the chatbot
   - timestamp: When the conversation occurred

2. **faqs**: Stores frequently asked questions and answers
   - id: Primary key
   - question: The FAQ question
   - answer: The FAQ answer
   - category: Category for grouping FAQs

## How It Works

1. **FAQ Matching**: When a user sends a message, the system first tries to find a matching FAQ using keyword matching with NLTK preprocessing.

2. **Transformer Model**: If no FAQ match is found, the system uses Microsoft's DialoGPT model to generate a contextual response.

3. **Conversation Logging**: All interactions are stored in the SQLite database for future reference and analysis.

4. **Frontend Interface**: The web interface provides a clean, responsive chat experience with access to FAQs.

## Customization

- Add more FAQs by inserting records into the `faqs` table
- Modify the transformer model by changing the `model_name` variable in `app.py`
- Adjust response parameters like temperature and max_length in the `generate_response` function
- Customize the UI by modifying the HTML, CSS, and JavaScript files

## Troubleshooting

- If you encounter issues with model loading, ensure you have sufficient RAM (at least 4GB recommended)
- For slow response times, consider using a lighter transformer model
- If FAQs aren't matching correctly, adjust the threshold in the `find_faq_match` function

## License

This project is open source and available under the MIT License.