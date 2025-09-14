from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from legal_processor import process_legal_query, analyze_legal_document
import json
import os
from datetime import datetime
import tempfile
import uuid
import wave
import io

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Feedback storage
FEEDBACK_FILE = "feedback.json"

def save_feedback(user_input, response, feedback, rating):
    """Save user feedback to a JSON file."""
    feedback_data = {
        "timestamp": datetime.now().isoformat(),
        "user_input": user_input,
        "response": response,
        "feedback": feedback,
        "rating": rating
    }
    
    try:
        if os.path.exists(FEEDBACK_FILE):
            with open(FEEDBACK_FILE, 'r') as f:
                data = json.load(f)
        else:
            data = []
        
        data.append(feedback_data)
        
        with open(FEEDBACK_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving feedback: {e}")

def convert_audio_to_text(audio_data):
    """Convert audio data to text using speech recognition."""
    try:
        # Create a recognizer instance
        recognizer = sr.Recognizer()
        
        # Create temporary audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_audio:
            tmp_audio.write(audio_data)
            tmp_audio_path = tmp_audio.name
        
        try:
            # Use the audio file for recognition
            with sr.AudioFile(tmp_audio_path) as source:
                audio = recognizer.record(source)
            
            # Recognize speech using Google Speech Recognition
            text = recognizer.recognize_google(audio)
            return text
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(tmp_audio_path)
            except:
                pass
                
    except sr.UnknownValueError:
        return "Sorry, I could not understand the audio."
    except sr.RequestError as e:
        return f"Error with speech recognition service: {e}"
    except Exception as e:
        return f"Error processing audio: {str(e)}"

@app.route('/api/voice-input', methods=['POST'])
def voice_input():
    """Handle voice input and convert to text."""
    try:
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400
        
        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({"error": "No audio file selected"}), 400
        
        # Read audio file content
        audio_data = audio_file.read()
        
        # Convert audio to text
        text_result = convert_audio_to_text(audio_data)
        
        if text_result.startswith("Sorry") or text_result.startswith("Error"):
            return jsonify({
                "error": text_result,
                "timestamp": datetime.now().isoformat()
            }), 400
        
        return jsonify({
            "text": text_result,
            "timestamp": datetime.now().isoformat(),
            "status": "success"
        })
        
    except Exception as e:
        return jsonify({"error": f"Voice input processing failed: {str(e)}"}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests."""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({"error": "No message provided"}), 400
        
        # Process the legal query
        response = process_legal_query(user_message)
        
        return jsonify({
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze-document', methods=['POST'])
def analyze_document():
    """Handle document analysis requests"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Get file extension
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        # Check if file type is supported
        if file_extension not in ['.pdf', '.docx', '.doc']:
            return jsonify({"error": "Unsupported file format. Please upload PDF or DOCX files."}), 400
        
        # Read file content
        file_content = file.read()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            tmp_file.write(file_content)
            tmp_path = tmp_file.name
        
        try:
            # Analyze the document
            analysis_result = analyze_legal_document(tmp_path, file_extension)
            
            return jsonify({
                "analysis": analysis_result,
                "filename": file.filename,
                "file_type": file_extension,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            })
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(tmp_path)
            except:
                pass
                
    except Exception as e:
        return jsonify({"error": f"Document analysis failed: {str(e)}"}), 500

@app.route('/api/feedback', methods=['POST'])
def feedback():
    """Handle user feedback."""
    try:
        data = request.get_json()
        save_feedback(
            data.get('user_input', ''),
            data.get('response', ''),
            data.get('feedback', ''),
            data.get('rating', '')
        )
        
        return jsonify({"status": "success"})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Legal AI Assistant",
        "timestamp": datetime.now().isoformat(),
        "features": ["chat", "document_analysis", "feedback", "voice_input"]
    })

@app.route('/')
def serve_frontend():
    """Serve the frontend (for development)."""
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files."""
    return send_from_directory('../frontend', path)

if __name__ == '__main__':
    # Create uploads directory if it doesn't exist
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
    
    app.run(debug=True, port=5000)