
import requests
import logging
from datetime import datetime, timedelta
import os

class WeatherClient:
    def __init__(self):
        self.api_key = os.environ.get("WEATHER_API_KEY", "your_api_key_here")
        self.base_url = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
        
        # 서울 지역 좌표 (격자 x, y)
        self.default_nx = 60  # 서울 중구
        self.default_ny = 127
    
    def get_weather_forecast(self, nx=None, ny=None):
        """
        단기예보 조회
        """
        try:
            if nx is None:
                nx = self.default_nx
            if ny is None:
                ny = self.default_ny
            
            # 현재 시간 기준으로 조회
            now = datetime.now()
            base_date = now.strftime("%Y%m%d")
            
            # API 호출 시간 결정 (매 3시간마다 업데이트)
            hour = now.hour
            if hour < 2:
                base_date = (now - timedelta(days=1)).strftime("%Y%m%d")
                base_time = "2300"
            elif hour < 5:
                base_time = "0200"
            elif hour < 8:
                base_time = "0500"
            elif hour < 11:
                base_time = "0800"
            elif hour < 14:
                base_time = "1100"
            elif hour < 17:
                base_time = "1400"
            elif hour < 20:
                base_time = "1700"
            elif hour < 23:
                base_time = "2000"
            else:
                base_time = "2300"
            
            params = {
                'serviceKey': self.api_key,
                'numOfRows': 60,
                'pageNo': 1,
                'dataType': 'JSON',
                'base_date': base_date,
                'base_time': base_time,
                'nx': nx,
                'ny': ny
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_weather_data(data)
            else:
                logging.error(f"날씨 API 호출 실패: {response.status_code}")
                return None
                
        except Exception as e:
            logging.error(f"날씨 정보 조회 중 오류: {str(e)}")
            return None
    
    def parse_weather_data(self, data):
        """
        API 응답 데이터 파싱
        """
        try:
            if data['response']['header']['resultCode'] != '00':
                return None
            
            items = data['response']['body']['items']['item']
            
            # 현재 시간 기준으로 가장 가까운 예보 데이터 찾기
            now = datetime.now()
            current_date = now.strftime("%Y%m%d")
            current_hour = f"{now.hour:02d}00"
            
            weather_info = {}
            
            for item in items:
                fcst_date = item['fcstDate']
                fcst_time = item['fcstTime']
                category = item['category']
                fcst_value = item['fcstValue']
                
                # 현재 시간과 가장 가까운 예보 시간의 데이터만 수집
                if fcst_date == current_date:
                    if category not in weather_info:
                        weather_info[category] = fcst_value
            
            return self.format_weather_info(weather_info)
            
        except Exception as e:
            logging.error(f"날씨 데이터 파싱 중 오류: {str(e)}")
            return None
    
    def format_weather_info(self, weather_data):
        """
        날씨 정보를 한국어로 포맷팅
        """
        try:
            # 하늘 상태 코드 변환
            sky_code = weather_data.get('SKY', '1')
            sky_conditions = {
                '1': '맑음',
                '3': '구름많음', 
                '4': '흐림'
            }
            
            # 강수 형태 코드 변환
            pty_code = weather_data.get('PTY', '0')
            precipitation_types = {
                '0': '없음',
                '1': '비',
                '2': '비/눈',
                '3': '눈',
                '4': '소나기'
            }
            
            # 기온 정보
            temp = weather_data.get('TMP', 'N/A')
            
            # 습도
            humidity = weather_data.get('REH', 'N/A')
            
            # 강수확률
            pop = weather_data.get('POP', 'N/A')
            
            weather_summary = f"""현재 서울 날씨 정보입니다:
🌤️ 하늘상태: {sky_conditions.get(sky_code, '정보없음')}
🌡️ 기온: {temp}°C
💧 습도: {humidity}%
☔ 강수확률: {pop}%
🌧️ 강수형태: {precipitation_types.get(pty_code, '정보없음')}

무대미술 작업할 때 날씨도 영감을 주곤 해요!"""
            
            return weather_summary
            
        except Exception as e:
            logging.error(f"날씨 정보 포맷팅 중 오류: {str(e)}")
            return "죄송합니다. 날씨 정보를 불러오는데 문제가 있었어요."

# 전역 날씨 클라이언트 인스턴스
weather_client = WeatherClient()
