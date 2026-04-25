# src/llm/answer.py

import os
from dotenv import load_dotenv
from google import genai 

class AnswerGenerator:
    def __init__(self, model_name="models/gemini-2.5-flash"):
        load_dotenv()

        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError("GOOGLE_API_KEY missing in .env file")

        # Naya Client initialize karne ka tarika
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generate(self, prompt):
        try:
            # Expert GitHub Assistant ka context
            full_prompt = f"You are an expert GitHub repository assistant.\n\n{prompt}"

            # API call using the updated model
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=full_prompt
            )

            return response.text.strip()

        except Exception as e:
            return f"LLM Error: {str(e)}"