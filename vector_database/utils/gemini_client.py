import os
import google.generativeai as genai
from dotenv import load_dotenv

# load .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("❌ GEMINI_API_KEY chưa được set trong .env")

# config
genai.configure(api_key=api_key)

def generate_answer(system_prompt: str, chat_prompt: str, context: str, question: str) -> str:
    """
    Gọi Gemini để tạo câu trả lời
    """
    model = genai.GenerativeModel("gemini-2.0-flash")

    full_prompt = f"""{system_prompt}

{chat_prompt.format(context=context, question=question)}"""

    response = model.generate_content(
        full_prompt,
        generation_config={
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "max_output_tokens": 1024
        }
    )

    return response.text
