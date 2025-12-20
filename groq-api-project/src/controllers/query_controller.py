import os
from flask import request, jsonify, Response
from src.services.groq_service import GroqService
from src.services.ner_service import NerService


class QueryController:
    def __init__(self):
        """Initialize Query controller with Groq and NER services"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        self.groq_service = GroqService(api_key)
        self.ner_service = NerService()
    
    def execute_query(self):
        """Execute a query on a specific model with PII filtering"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"success": False, "error": "Request body is required"}), 400
            
            model = data.get("model")
            query = data.get("query")
            user_id = data.get("user_id")
            skip_ner = data.get("skip_ner", False)
            
            if not model or not query:
                return jsonify({"success": False, "error": "Model and query are required"}), 400
            
            # Step 1: Filter PII from query using NER
            if not skip_ner:
                ner_result = self.ner_service.filter_pii(query, user_id)
                filtered_query = ner_result.get("filtered_text", query)
                
                # Include NER metadata in response
                ner_metadata = {
                    "ner_used": ner_result.get("ner_used", False),
                    "entities_removed": ner_result.get("entities_removed", 0),
                    "detection_strategy": ner_result.get("detection_strategy"),
                }
            else:
                filtered_query = query
                ner_metadata = {
                    "ner_used": False,
                    "entities_removed": 0,
                    "skipped": True
                }
            
            # Step 2: Send filtered query to Groq
            response = self.groq_service.query_model(model, filtered_query)
            
            return jsonify({
                "success": True,
                "response": response,
                "ner_metadata": ner_metadata,
                "original_query": query,
                "filtered_query": filtered_query
            }), 200
        except Exception as error:
            print(f"Query execution error: {error}")
            return jsonify({"success": False, "error": "Failed to process query"}), 500
    
    def execute_query_stream(self):
        """Stream a query response from a specific model with PII filtering"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"success": False, "error": "Request body is required"}), 400
            
            model = data.get("model")
            query = data.get("query")
            user_id = data.get("user_id")
            skip_ner = data.get("skip_ner", False)
            
            if not model or not query:
                return jsonify({"success": False, "error": "Model and query are required"}), 400
            
            # Step 1: Filter PII from query using NER
            if not skip_ner:
                ner_result = self.ner_service.filter_pii(query, user_id)
                filtered_query = ner_result.get("filtered_text", query)
                entities_removed = ner_result.get("entities_removed", 0)
            else:
                filtered_query = query
                entities_removed = 0
            
            def generate():
                try:
                    # Send NER metadata first
                    yield f"data: {{'ner_metadata': {{'entities_removed': {entities_removed}, 'original_query': '{query}', 'filtered_query': '{filtered_query}'}}}}\n\n"
                    
                    # Stream Groq response
                    stream = self.groq_service.query_model_stream(model, filtered_query)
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
