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
        logging.info("채팅 요청을 받았습니다.")
        data = request.get_json()
        logging.info(f"받은 데이터: {data}")

        if not data or 'message' not in data:
            logging.error("메시지가 없음")
            return jsonify({'error': '메시지가 필요합니다.'}), 400

        user_message = data['message'].strip()
        if not user_message:
            logging.error("빈 메시지")
            return jsonify({'error': '빈 메시지는 처리할 수 없습니다.'}), 400

        logging.info(f"사용자 메시지: {user_message}")

        # 날씨 관련 질문 체크
        weather_keywords = ['날씨', '기온', '비', '눈', '맑', '흐림', '구름', '온도', '습도']
        if any(keyword in user_message for keyword in weather_keywords):
            from weather_client import weather_client
            
            # 지역 추출 시도
            region = None
            for region_name in weather_client.regions.keys():
                if region_name in user_message:
                    region = region_name
                    break
            
            # 내일/중기예보 관련 키워드 체크
            mid_keywords = ['내일', '모레', '이번주', '다음주', '며칠', '앞으로', '중기', '예보']
            is_mid_forecast = any(keyword in user_message for keyword in mid_keywords)
            
            weather_info = ""
            if is_mid_forecast:
                # 중기예보 조회
                mid_forecast = weather_client.get_mid_forecast(region)
                if mid_forecast:
                    weather_info += f"[중기예보: {mid_forecast}]\n\n"
            
            # 현재 날씨도 함께 제공
            current_weather = weather_client.get_weather_forecast(region)
            if current_weather:
                weather_info += f"[현재 날씨: {current_weather}]"
            
            if weather_info:
                user_message_with_weather = f"{user_message}\n\n{weather_info}"
                bot_response = generate_chat_response(user_message_with_weather)
            else:
                bot_response = generate_chat_response(user_message)
        else:
            # Gemini API를 통해 응답 생성
            bot_response = generate_chat_response(user_message)
        logging.info(f"봇 응답 생성 완료: {bot_response[:50]}...")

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

@app.route('/weather', methods=['GET'])
def get_weather():
    """날씨 정보 API 엔드포인트"""
    try:
        region = request.args.get('region', '서울')
        from weather_client import weather_client
        weather_info = weather_client.get_weather_forecast(region)

        if weather_info:
            # 날씨 정보 파싱
            weather_data = parse_weather_for_header(weather_info, region)
            return jsonify({
                'status': 'success',
                'weather': weather_data,
                'region': region
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '날씨 정보를 가져올 수 없습니다.'
            })
    except Exception as e:
        logging.error(f"날씨 정보 조회 오류: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': '날씨 서비스 오류'
        })

@app.route('/weather/regions', methods=['GET'])
def get_regions():
    """지원 지역 목록 API 엔드포인트"""
    try:
        from weather_client import weather_client
        return jsonify({
            'status': 'success',
            'regions': list(weather_client.regions.keys())
        })
    except Exception as e:
        logging.error(f"지역 목록 조회 오류: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': '지역 정보 오류'
        })

@app.route('/weather/mid', methods=['GET'])
def get_mid_forecast():
    """중기예보 API 엔드포인트"""
    try:
        region = request.args.get('region', '서울')
        from weather_client import weather_client
        mid_forecast = weather_client.get_mid_forecast(region)

        if mid_forecast:
            return jsonify({
                'status': 'success',
                'forecast': mid_forecast,
                'region': region
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '중기예보 정보를 가져올 수 없습니다.'
            })
    except Exception as e:
        logging.error(f"중기예보 조회 오류: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': '중기예보 서비스 오류'
        })

def parse_weather_for_header(weather_text, region='서울'):
    """헤더용 날씨 정보 파싱"""
    try:
        # 기본값
        weather_data = {
            'temperature': 'N/A',
            'condition': '정보없음',
            'humidity': 'N/A',
            'precipitation': '0',
            'region': region
        }

        lines = weather_text.split('\n')
        for line in lines:
            if '기온:' in line:
                temp = line.split('기온:')[1].strip().replace('°C', '')
                weather_data['temperature'] = temp
            elif '하늘상태:' in line:
                condition = line.split('하늘상태:')[1].strip()
                weather_data['condition'] = condition
            elif '습도:' in line:
                humidity = line.split('습도:')[1].strip().replace('%', '')
                weather_data['humidity'] = humidity
            elif '강수확률:' in line:
                precipitation = line.split('강수확률:')[1].strip().replace('%', '')
                weather_data['precipitation'] = precipitation

        return weather_data
    except Exception as e:
        logging.error(f"날씨 데이터 파싱 오류: {str(e)}")
        return {
            'temperature': 'N/A',
            'condition': '정보없음',
            'humidity': 'N/A',
            'precipitation': '0',
            'region': region
        }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)