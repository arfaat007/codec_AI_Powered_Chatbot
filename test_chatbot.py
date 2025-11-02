import requests
import json
import time

def test_chatbot():
    """Test the chatbot API endpoints"""
    
    base_url = "http://localhost:5000"
    
    # Test chat endpoint
    print("Testing chat endpoint...")
    
    test_messages = [
        "Hello, how are you?",
        "What are your hours of operation?",
        "How can I reset my password?",
        "Tell me a joke"
    ]
    
    user_id = "test_user_123"
    
    for message in test_messages:
        print(f"\nSending: {message}")
        
        payload = {
            "message": message,
            "user_id": user_id
        }
        
        try:
            response = requests.post(
                f"{base_url}/chat",
                headers={"Content-Type": "application/json"},
                data=json.dumps(payload)
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Response: {result['bot_response']}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to the server. Make sure the Flask app is running.")
            return
        except Exception as e:
            print(f"Error: {str(e)}")
        
        # Add a small delay between requests
        time.sleep(1)
    
    # Test FAQ endpoint
    print("\n\nTesting FAQ endpoint...")
    try:
        response = requests.get(f"{base_url}/faqs")
        if response.status_code == 200:
            faqs = response.json()
            print("FAQs loaded successfully:")
            for category, questions in faqs.items():
                print(f"  {category}: {len(questions)} questions")
        else:
            print(f"Error loading FAQs: {response.status_code}")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test history endpoint
    print("\n\nTesting history endpoint...")
    try:
        response = requests.get(f"{base_url}/history/{user_id}")
        if response.status_code == 200:
            history = response.json()
            print(f"Conversation history for {user_id}: {len(history)} messages")
        else:
            print(f"Error loading history: {response.status_code}")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    test_chatbot()