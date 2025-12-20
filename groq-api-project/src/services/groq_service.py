from groq import Groq
from typing import List, AsyncIterator


class GroqService:
    def __init__(self, api_key: str):
        """Initialize Groq service with API key"""
        self.groq = Groq(api_key=api_key)
    
    def get_available_models(self) -> List[str]:
        """Fetch available models from Groq"""
        try:
            models = self.groq.models.list()
            return [model.id for model in models.data]
        except Exception as error:
            print(f"Error fetching models from Groq: {error}")
            raise
    
    def query_model(self, model: str, query: str) -> str:
        """Execute a query on a specific model"""
        try:
            response = self.groq.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": query}]
            )
            return response.choices[0].message.content or "No response"
        except Exception as error:
            print(f"Error querying Groq: {error}")
            raise
    
    def query_model_stream(self, model: str, query: str):
        """Stream a query response from Groq"""
        try:
            stream = self.groq.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": query}],
                stream=True
            )
            return stream
        except Exception as error:
            print(f"Error streaming from Groq: {error}")
            raise
