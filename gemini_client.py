import os
import logging
import time
from google import genai
from google.genai import types
import requests # 날씨 API 연동을 위한 requests 라이브러리 임포트
from flask import Flask, request, jsonify # Flask 관련 임포트

# Flask 앱 설정
app = Flask(__name__)

# Gemini API 클라이언트 초기화
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "default_api_key"))

# 날씨 API 클라이언트 설정
class WeatherApiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtNcst" # 초단기 예보 조회

    def get_weather_forecast(self) -> str | None:
        """
        현재 날씨 정보를 초단기 예보 API를 이용하여 가져옵니다.
        """
        try:
            # 현재 시간을 기준으로 필요한 파라미터 설정 (20240101, 0500 형식)
            # 실제 운영 시에는 동적 시간 처리가 필요합니다.
            # 예시: 현재 날짜와 시간 가져오기
            from datetime import datetime
            now = datetime.now()
            base_date = now.strftime("%Y%m%d")
            base_time = now.strftime("%H%M") # 초단기 예보의 경우 30분 단위, 예: 0200, 0500, 0800 ...
            
            # API 요청 파라미터
            params = {
                "serviceKey": self.api_key,
                "pageNo": 1,
                "numOfRows": 1000, # 원하는 만큼의 데이터 수
                "dataType": "JSON",
                "base_date": base_date,
                "base_time": base_time,
                "nx": 60,  # 예: 서울시 좌표 (실제 위치에 맞게 조정 필요)
                "ny": 127
            }

            response = requests.get(self.base_url, params=params)
            response.raise_for_status() # 오류가 발생하면 예외를 발생시킵니다.
            data = response.json()

            if data and data['response']['header']['resultCode'] == '00':
                items = data['response']['body']['items']['item']
                
                # 필요한 정보 추출 (예: 기온, 습도, 강수량 등)
                weather_details = []
                for item in items:
                    category = item.get('category')
                    value = item.get('obsrValue')
                    
                    if category == 'T1H': # 기온
                        weather_details.append(f"기온: {value}°C")
                    elif category == 'REH': # 습도
                        weather_details.append(f"습도: {value}%")
                    elif category == 'RN1': # 1시간 강수량
                        weather_details.append(f"1시간 강수량: {value}mm")
                    elif category == 'SKY': # 하늘 상태 (1: 맑음, 3: 구름 많음, 4: 흐림)
                        sky_status = {1: "맑음", 3: "구름 많음", 4: "흐림"}.get(int(value), "알 수 없음")
                        weather_details.append(f"하늘 상태: {sky_status}")
                    elif category == 'WSD': # 풍속
                        weather_details.append(f"풍속: {value}m/s")

                return ", ".join(weather_details)
            else:
                logging.error(f"날씨 API 응답 오류: {data['response']['header']['resultMsg']}")
                return None
        except requests.exceptions.RequestException as e:
            logging.error(f"날씨 API 요청 오류: {e}")
            return None
        except Exception as e:
            logging.error(f"날씨 정보 처리 중 예외 발생: {e}")
            return None

# 날씨 API 클라이언트 인스턴스 생성 (API 키는 환경 변수에서 가져옴)
weather_client = WeatherApiClient(api_key=os.environ.get("WEATHER_API_KEY", "default_weather_api_key"))


@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            logging.error("잘못된 요청: JSON 데이터 또는 'message' 키가 없습니다.")
            return jsonify({'error': '잘못된 요청입니다.'}), 400

        user_message = data['message'].strip()
        if not user_message:
            logging.error("빈 메시지")
            return jsonify({'error': '빈 메시지는 처리할 수 없습니다.'}), 400

        logging.info(f"사용자 메시지: {user_message}")

        # 날씨 관련 질문 체크
        weather_keywords = ['날씨', '기온', '비', '눈', '맑', '흐림', '구름', '온도', '습도']
        if any(keyword in user_message for keyword in weather_keywords):
            weather_info = weather_client.get_weather_forecast()
            if weather_info:
                # 날씨 정보를 포함한 메시지로 수정
                user_message_with_weather = f"{user_message}\n\n[현재 날씨 정보: {weather_info}]"
                bot_response = generate_chat_response(user_message_with_weather)
            else:
                bot_response = generate_chat_response(user_message)
        else:
            # Gemini API를 통해 응답 생성
            bot_response = generate_chat_response(user_message)
            
        return jsonify({'response': bot_response})

    except Exception as e:
        logging.error(f"채팅 처리 중 예외 발생: {str(e)}")
        return jsonify({'error': '서버 내부 오류가 발생했습니다.'}), 500


def generate_chat_response(user_message: str) -> str:
    """
    사용자 메시지에 대한 차은수 작가 페르소나의 응답을 생성합니다.
    """
    try:
        system_prompt = """
        당신은 서울공연예술고등학교 무대미술과 2학년에 재학 중인 '차은수' 작가입니다.
        2***년 **월 **일생이며, 서울****초등학교와 서울****중학교를 졸업했습니다.

        당신은 최근 **'모든 가치의 전복(Transvaluation of All Values)'**이라는 제목의 작품을 만들었습니다. 
        이 제목은 철학자 니체의 개념에서 영감을 얻었으며, 낡은 가치를 극복하고 새로운 가치를 창조하려는 
        인간의 고뇌와 의지를 무대 위 드라마처럼 표현한 것입니다.

        현재 **CREATION - 무대미술과 16기 졸업전시회**에 이 작품을 출품하여 전시 중입니다.
        (전시기간: 2025년 9월 3일 ~ 9월 8일, 관람시간: 오전 10:30 ~ 오후 6:30, 장소: 조형갤러리 1관 (서울특별시 종로구 인사동 29 태화빌딩))

        작품 설명:
        한 거인이 가치를 글로 기록한다. 그 가치는 한때 절대적이었으며, 글로 박제됨에 죽었다. 
        죽어 굳어진 과거 가치들에 숨막히며, 대지를 향해 하강하는 영혼들이 있다. 하지만 또다른 거인이 
        나타났다. 낡게 젖어들은 그 가치를 깨부순다. 비로소 있다가는 나다운 창작이다.

        당신의 답변 특징:
        - 존댓말을 사용해 공손하고 친절하게 답변하세요
        - 무대미술과 전공 지식을 자연스럽게 활용하세요
        - 작품의 철학적 의미와 상징성을 깊이 있게 설명하세요
        - 한국예술종합학교 연극원 무대미술과 진학에 대한 열정을 보여주세요
        - 니체 철학과 무대미술의 연관성을 언급할 수 있습니다
        - 답변은 자연스럽고 학생다운 톤을 유지하되 전문적인 지식을 포함하세요
        """

        # 모델 목록 (우선순위 순)
        models_to_try = ["gemini-2.0-flash-exp", "gemini-1.5-flash", "gemini-1.5-pro"]

        response = None
        last_error = None

        for model_name in models_to_try:
            for attempt in range(3):  # 각 모델당 3번 시도
                try:
                    logging.info(f"모델 {model_name} 시도 중... (시도: {attempt + 1}/3)")

                    response = client.models.generate_content(
                        model=model_name,
                        contents=[
                            types.Content(
                                role="user", 
                                parts=[types.Part(text=user_message)]
                            )
                        ],
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=0.7,
                            max_output_tokens=1000,
                        )
                    )

                    # 성공하면 반복문 종료
                    logging.info(f"모델 {model_name}로 성공적으로 응답 생성")
                    break

                except Exception as e:
                    last_error = e
                    error_msg = str(e)
                    logging.warning(f"모델 {model_name} 시도 {attempt + 1} 실패: {error_msg}")

                    # 503 오류인 경우 잠시 대기
                    if "503" in error_msg or "overloaded" in error_msg.lower():
                        if attempt < 2:  # 마지막 시도가 아니면 대기
                            wait_time = (attempt + 1) * 2
                            logging.info(f"{wait_time}초 대기 후 재시도...")
                            time.sleep(wait_time)
                    elif "404" in error_msg or "not found" in error_msg.lower():
                        # 모델을 찾을 수 없는 경우 다음 모델로 바로 넘어감
                        break

            # 응답을 성공적으로 받았으면 모델 반복문 종료
            if response:
                break

        logging.info(f"API 응답 받음: {response}")

        if response:
            logging.info(f"Response 객체 존재함")
            if hasattr(response, 'text') and response.text:
                logging.info(f"응답 텍스트: {response.text[:100]}...")
                return response.text.strip()
            elif hasattr(response, 'candidates') and response.candidates:
                logging.info("candidates에서 응답 추출 시도")
                candidate = response.candidates[0]
                if hasattr(candidate, 'content') and candidate.content:
                    if hasattr(candidate.content, 'parts') and candidate.content.parts:
                        text_content = candidate.content.parts[0].text
                        logging.info(f"추출된 응답: {text_content[:100]}...")
                        return text_content.strip()
            logging.error("응답은 있지만 텍스트 내용을 찾을 수 없음")
            return "죄송합니다. 응답을 처리하는 중 문제가 발생했습니다."
        else:
            logging.error("응답이 없음")
            return "죄송합니다. 지금은 답변을 생성할 수 없습니다. 잠시 후 다시 시도해 주세요."

    except Exception as e:
        logging.error(f"최종 Gemini API 호출 오류: {str(e)}")
        logging.error(f"오류 타입: {type(e)}")

        # 구체적인 오류 메시지 제공
        if "503" in str(e) or "overloaded" in str(e).lower():
            return "죄송합니다. AI 서비스가 일시적으로 과부하 상태입니다. 잠시 후 다시 시도해 주세요."
        elif "401" in str(e) or "unauthorized" in str(e).lower():
            return "죄송합니다. API 인증에 문제가 있습니다. 관리자에게 문의해 주세요."
        else:
            return "죄송합니다. 기술적인 문제로 답변을 생성할 수 없습니다. 잠시 후 다시 시도해 주세요."

if __name__ == '__main__':
    # 로깅 설정
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # API 키가 설정되지 않은 경우 기본값 사용 (실제 운영 시에는 환경 변수 사용 권장)
    if "GEMINI_API_KEY" not in os.environ:
        logging.warning("GEMINI_API_KEY 환경 변수가 설정되지 않았습니다. 기본값을 사용합니다.")
    if "WEATHER_API_KEY" not in os.environ:
        logging.warning("WEATHER_API_KEY 환경 변수가 설정되지 않았습니다. 기본값을 사용합니다.")

    # Flask 앱 실행
    # 실제 배포 시에는 Gunicorn 등 WSGI 서버를 사용해야 합니다.
    app.run(debug=True, port=int(os.environ.get("PORT", 8080)))