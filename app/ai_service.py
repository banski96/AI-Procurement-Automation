
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()

MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt: str) -> str:

    response = client.interactions.create(
        model=MODEL,
        input=prompt
    )

    return response.output_text
