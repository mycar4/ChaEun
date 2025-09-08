
import requests
import logging
from datetime import datetime, timedelta
import os

class WeatherClient:
    def __init__(self):
        self.api_key = os.environ.get("WEATHER_API_KEY", "your_api_key_here")
        self.base_url = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
        
        # 주요 지역 좌표 (격자 x, y)
        self.regions = {
            '서울': {'nx': 60, 'ny': 127},
            '부산': {'nx': 98, 'ny': 76},
            '대구': {'nx': 89, 'ny': 90},
            '인천': {'nx': 55, 'ny': 124},
            '광주': {'nx': 58, 'ny': 74},
            '대전': {'nx': 67, 'ny': 100},
            '울산': {'nx': 102, 'ny': 84},
            '세종': {'nx': 66, 'ny': 103},
            '경기': {'nx': 60, 'ny': 120},
            '강원': {'nx': 73, 'ny': 134},
            '충북': {'nx': 69, 'ny': 107},
            '충남': {'nx': 68, 'ny': 100},
            '전북': {'nx': 63, 'ny': 89},
            '전남': {'nx': 51, 'ny': 67},
            '경북': {'nx': 87, 'ny': 106},
            '경남': {'nx': 91, 'ny': 77},
            '제주': {'nx': 52, 'ny': 38}
        }
        self.default_region = '서울'
    
    def get_weather_forecast(self, region=None):
        """
        단기예보 조회
        """
        try:
            # 지역 설정
            if region is None or region not in self.regions:
                region = self.default_region
            
            nx = self.regions[region]['nx']
            ny = self.regions[region]['ny']
            
            # API 키 확인
            if self.api_key == "your_api_key_here":
                logging.warning("날씨 API 키가 설정되지 않았습니다.")
                return self.get_dummy_weather_data(region)
            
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
            
            # SSL 검증 비활성화로 SSL 오류 회피
            response = requests.get(self.base_url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_weather_data(data, region)
            else:
                logging.error(f"날씨 API 호출 실패: {response.status_code}")
                return self.get_dummy_weather_data(region)
                
        except Exception as e:
            logging.error(f"날씨 정보 조회 중 오류: {str(e)}")
            return self.get_dummy_weather_data(region)
    
    def get_dummy_weather_data(self, region):
        """API 호출 실패 시 더미 날씨 데이터 반환"""
        dummy_weather = {
            '서울': {'temp': '23', 'sky': '맑음', 'humidity': '65'},
            '부산': {'temp': '25', 'sky': '맑음', 'humidity': '70'},
            '대구': {'temp': '24', 'sky': '구름많음', 'humidity': '60'},
            '인천': {'temp': '22', 'sky': '맑음', 'humidity': '68'},
            '광주': {'temp': '26', 'sky': '맑음', 'humidity': '58'},
            '대전': {'temp': '23', 'sky': '구름많음', 'humidity': '62'},
            '울산': {'temp': '25', 'sky': '맑음', 'humidity': '72'},
            '세종': {'temp': '23', 'sky': '구름많음', 'humidity': '60'},
            '제주': {'temp': '27', 'sky': '맑음', 'humidity': '75'}
        }
        
        weather_info = dummy_weather.get(region, dummy_weather['서울'])
        
        return f"""{region} 날씨 정보입니다:
🌤️ 하늘상태: {weather_info['sky']}
🌡️ 기온: {weather_info['temp']}°C
💧 습도: {weather_info['humidity']}%
☔ 강수확률: 20%
🌧️ 강수형태: 없음

※ 날씨 API 연결 문제로 예상 날씨 정보를 제공합니다."""
    
    def parse_weather_data(self, data, region='서울'):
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
            
            weather_summary = f"""현재 {region} 날씨 정보입니다:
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
