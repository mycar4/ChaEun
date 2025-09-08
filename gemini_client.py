import os
import logging
from google import genai
from google.genai import types

# Gemini API 클라이언트 초기화
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "default_api_key"))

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

        response = client.models.generate_content(
            model="gemini-2.5-flash",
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
        logging.error(f"Gemini API 호출 오류: {str(e)}")
        logging.error(f"오류 타입: {type(e)}")
        return "죄송합니다. 기술적인 문제로 답변을 생성할 수 없습니다. 잠시 후 다시 시도해 주세요."