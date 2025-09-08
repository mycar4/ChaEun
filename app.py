import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from gemini_client import generate_chat_response

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key_for_development")
CORS(app)

@app.route('/')
def index():
    """메인 챗봇 페이지"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """챗봇 메시지 처리 엔드포인트"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': '메시지가 필요합니다.'}), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({'error': '빈 메시지는 처리할 수 없습니다.'}), 400
        
        # Gemini API를 통해 응답 생성
        bot_response = generate_chat_response(user_message)
        
        return jsonify({
            'response': bot_response,
            'status': 'success'
        })
    
    except Exception as e:
        logging.error(f"채팅 처리 중 오류 발생: {str(e)}")
        return jsonify({
            'error': '죄송합니다. 답변을 생성하는 데 문제가 발생했습니다.',
            'status': 'error'
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
