import os
from flask import request, jsonify, Response
from src.services.groq_service import GroqService


class QueryController:
    def __init__(self):
        """Initialize Query controller with Groq service"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        self.groq_service = GroqService(api_key)
    
    def execute_query(self):
        """Execute a query on a specific model"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"success": False, "error": "Request body is required"}), 400
            
            model = data.get("model")
            query = data.get("query")
            
            if not model or not query:
                return jsonify({"success": False, "error": "Model and query are required"}), 400
            
            response = self.groq_service.query_model(model, query)
            return jsonify({"success": True, "response": response}), 200
        except Exception as error:
            return jsonify({"success": False, "error": "Failed to process query"}), 500
    
    def execute_query_stream(self):
        """Stream a query response from a specific model"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"success": False, "error": "Request body is required"}), 400
            
            model = data.get("model")
            query = data.get("query")
            
            if not model or not query:
                return jsonify({"success": False, "error": "Model and query are required"}), 400
            
            def generate():
                try:
                    stream = self.groq_service.query_model_stream(model, query)
                    for chunk in stream:
                        if chunk.choices[0].delta.content:
                            content = chunk.choices[0].delta.content
                            yield f"data: {{'content': '{content}'}}\n\n"
                    yield "data: [DONE]\n\n"
                except Exception as error:
                    print(f"Streaming error: {error}")
                    yield f"data: {{'error': 'Failed to stream query'}}\n\n"
            
            return Response(generate(), mimetype="text/event-stream")
        except Exception as error:
            print(f"Streaming error: {error}")
            return jsonify({"success": False, "error": "Failed to stream query"}), 500
