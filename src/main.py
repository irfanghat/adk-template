import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

model = None
chat_sessions = {}

def initialize_vertex_ai():
    """Initialize Vertex AI with service account credentials"""
    try:
        project_id = os.getenv('GOOGLE_CLOUD_PROJECT')
        location = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
        
        if not project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT environment variable not set")
        
        vertexai.init(project=project_id, location=location)
        
        global model
        model = GenerativeModel('gemini-2.5-pro')
        
        logger.info(f"Vertex AI initialized (Project: {project_id}, Location: {location})")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize Vertex AI: {e}")
        return False

initialize_vertex_ai()

@app.route('/chat', methods=['POST'])
def chat():
    """
    Multi-turn conversation with context
    
    Request body:
    {
        "message": "Your message here",
        "session_id": "optional-session-id",
        "history": [  // optional conversation history
            {"role": "user", "content": "Previous message"},
            {"role": "assistant", "content": "Previous response"}
        ]
    }
    """
    try:
        data = request.json
        message = data.get('message')
        session_id = data.get('session_id', 'default')
        history = data.get('history', [])
        
        if not message:
            return jsonify({"error": "Message is required"}), 400
        
        if not model:
            return jsonify({"error": "Vertex AI not initialized"}), 500
        
        # Build conversation context
        context = ""
        if history:
            for msg in history:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                context += f"{role.capitalize()}: {content}\n"
        
        context += f"User: {message}\nAssistant:"
        
        # Generate response
        logger.info(f"Chat message from session {session_id}")
        
        response = model.generate_content(context)
        
        return jsonify({
            "success": True,
            "message": message,
            "response": response.text,
            "session_id": session_id
        })
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8003))
    app.run(host='0.0.0.0', port=port, debug=True)