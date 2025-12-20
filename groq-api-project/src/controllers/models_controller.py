import os
from flask import jsonify
from src.services.groq_service import GroqService


class ModelsController:
    def __init__(self):
        """Initialize Models controller with Groq service"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        self.groq_service = GroqService(api_key)
    
    def get_models(self):
        """Get list of available models"""
        try:
            models = self.groq_service.get_available_models()
            return jsonify({"success": True, "models": models}), 200
        except Exception as error:
            return jsonify({"success": False, "error": "Failed to fetch models"}), 500
