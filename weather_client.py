
import requests
import logging
from datetime import datetime, timedelta
import os

class WeatherClient:
    def __init__(self):
        self.api_key = os.environ.get("WEATHER_API_KEY", "your_api_key_here")
        self.base_url = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
        self.mid_forecast_url = "https://apis.data.go.kr/1360000/MidFcstInfoService/getMidFcst"
        
        # 주요 지역 좌표 (격자 x, y) 및 중기예보 지역 코드
        self.regions = {
            '서울': {'nx': 60, 'ny': 127, 'mid_code': '11B10101'},
            '부산': {'nx': 98, 'ny': 76, 'mid_code': '11H20201'},
            '대구': {'nx': 89, 'ny': 90, 'mid_code': '11H10701'},
            '인천': {'nx': 55, 'ny': 124, 'mid_code': '11B20201'},
            '광주': {'nx': 58, 'ny': 74, 'mid_code': '11F20501'},
            '대전': {'nx': 67, 'ny': 100, 'mid_code': '11C20401'},
            '울산': {'nx': 102, 'ny': 84, 'mid_code': '11H20101'},
            '세종': {'nx': 66, 'ny': 103, 'mid_code': '11C20401'},
            '경기': {'nx': 60, 'ny': 120, 'mid_code': '11B20601'},
            '강원': {'nx': 73, 'ny': 134, 'mid_code': '11D10301'},
            '충북': {'nx': 69, 'ny': 107, 'mid_code': '11C10301'},
            '충남': {'nx': 68, 'ny': 100, 'mid_code': '11C20101'},
            '전북': {'nx': 63, 'ny': 89, 'mid_code': '11F10201'},
            '전남': {'nx': 51, 'ny': 67, 'mid_code': '11F20401'},
            '경북': {'nx': 87, 'ny': 106, 'mid_code': '11H10201'},
            '경남': {'nx': 91, 'ny': 77, 'mid_code': '11H20301'},
            '제주': {'nx': 52, 'ny': 38, 'mid_code': '11G00201'}
        }
        self.default_region = '서울'
    
    def get_mid_forecast(self, region=None):
        """
        중기예보 조회 (3일 후부터 10일 후까지)
        """
        try:
            # 지역 설정
            if region is None or region not in self.regions:
                region = self.default_region
            
            mid_code = self.regions[region]['mid_code']
            
            # API 키 확인
            if self.api_key == "your_api_key_here":
                logging.warning("날씨 API 키가 설정되지 않았습니다.")
                return self.get_dummy_mid_forecast_data(region)
            
            # 중기예보는 06시, 18시에 발표
            now = datetime.now()
            base_date = now.strftime("%Y%m%d")
            
            if now.hour < 6:
                base_date = (now - timedelta(days=1)).strftime("%Y%m%d")
                base_time = "1800"
            elif now.hour < 18:
                base_time = "0600"
            else:
                base_time = "1800"
            
            params = {
                'serviceKey': self.api_key,
                'numOfRows': 10,
                'pageNo': 1,
                'dataType': 'JSON',
                'regId': mid_code,
                'tmFc': base_date + base_time
            }
            
            response = requests.get(self.mid_forecast_url, params=params, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_mid_forecast_data(data, region)
            else:
                logging.error(f"중기예보 API 호출 실패: {response.status_code}")
                return self.get_dummy_mid_forecast_data(region)
                
        except Exception as e:
            logging.error(f"중기예보 조회 중 오류: {str(e)}")
            return self.get_dummy_mid_forecast_data(region)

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
    
    def get_dummy_mid_forecast_data(self, region):
        """중기예보 API 호출 실패 시 더미 데이터 반환"""
        dummy_forecasts = {
            '서울': [
                {'date': '내일', 'condition': '맑음', 'temp_max': '25', 'temp_min': '15'},
                {'date': '모레', 'condition': '구름많음', 'temp_max': '23', 'temp_min': '14'},
                {'date': '3일후', 'condition': '흐림', 'temp_max': '22', 'temp_min': '13'}
            ],
            '부산': [
                {'date': '내일', 'condition': '맑음', 'temp_max': '27', 'temp_min': '18'},
                {'date': '모레', 'condition': '맑음', 'temp_max': '26', 'temp_min': '17'},
                {'date': '3일후', 'condition': '구름많음', 'temp_max': '24', 'temp_min': '16'}
            ]
        }
        
        forecasts = dummy_forecasts.get(region, dummy_forecasts['서울'])
        
        forecast_text = f"""{region} 중기예보입니다:

"""
        for forecast in forecasts:
            forecast_text += f"📅 {forecast['date']}: {forecast['condition']} (최고 {forecast['temp_max']}°C, 최저 {forecast['temp_min']}°C)\n"
        
        forecast_text += "\n※ 날씨 API 연결 문제로 예상 날씨 정보를 제공합니다."
        return forecast_text
    
    def parse_mid_forecast_data(self, data, region):
        """중기예보 데이터 파싱"""
        try:
            if data['response']['header']['resultCode'] != '00':
                return None
            
            items = data['response']['body']['items']['item']
            if not items:
                return None
                
            item = items[0] if isinstance(items, list) else items
            
            # 내일부터 3일간의 예보 정보 추출
            forecasts = []
            
            # 3일후부터 5일후까지 (중기예보는 3일후부터 시작)
            for i in range(3, 6):
                forecast_data = {}
                
                # 날짜 계산
                forecast_date = (datetime.now() + timedelta(days=i)).strftime("%m월 %d일")
                
                # 하늘상태와 강수확률
                wf_key = f'wf{i}Am' if i <= 7 else f'wf{i}'
                rnSt_key = f'rnSt{i}Am' if i <= 7 else f'rnSt{i}'
                
                condition = item.get(wf_key, '맑음')
                rain_prob = item.get(rnSt_key, '20')
                
                # 최고/최저 기온
                temp_max = item.get(f'taMax{i}', 'N/A')
                temp_min = item.get(f'taMin{i}', 'N/A')
                
                forecasts.append({
                    'date': forecast_date,
                    'condition': condition,
                    'temp_max': temp_max,
                    'temp_min': temp_min,
                    'rain_prob': rain_prob
                })
            
            return self.format_mid_forecast_info(forecasts, region)
            
        except Exception as e:
            logging.error(f"중기예보 데이터 파싱 중 오류: {str(e)}")
            return None
    
    def format_mid_forecast_info(self, forecasts, region):
        """중기예보 정보 포맷팅"""
        try:
            forecast_text = f"""{region} 중기예보입니다:

"""
            for forecast in forecasts:
                forecast_text += f"""📅 {forecast['date']}: {forecast['condition']} 
   🌡️ 최고 {forecast['temp_max']}°C, 최저 {forecast['temp_min']}°C
   ☔ 강수확률: {forecast['rain_prob']}%

"""
            
            forecast_text += "무대미술 작업할 때 며칠 앞 날씨도 미리 확인해두면 좋겠네요!"
            return forecast_text
            
        except Exception as e:
            logging.error(f"중기예보 포맷팅 중 오류: {str(e)}")
            return "죄송합니다. 중기예보 정보를 불러오는데 문제가 있었어요."

# 전역 날씨 클라이언트 인스턴스
weather_client = WeatherClient()
