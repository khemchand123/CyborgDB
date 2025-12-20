"""
Flask API for NER-based PII Detection and Filtering
Exposes the EnterprisePiiFilter as a REST API
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from EnterprisePiiFilter_MODULAR import ModularPiiFilter

app = Flask(__name__)
CORS(app)

# Initialize the PII filter
pii_filter = ModularPiiFilter()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "NER PII Filter",
        "strategy": pii_filter.detection_strategy
    }), 200

@app.route('/filter', methods=['POST'])
def filter_pii():
    """
    Filter PII from text
    
    Request Body:
    {
        "text": "Text containing PII...",
        "user_id": "optional_user_identifier"
    }
    
    Response:
    {
        "success": true,
        "original_text": "...",
        "filtered_text": "...",
        "entities_removed": 3,
        "detection_strategy": "llm_based",
        "entities": [...]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'text' field in request body"
            }), 400
        
        text = data.get('text')
        user_id = data.get('user_id')
        
        if not text or not isinstance(text, str):
            return jsonify({
                "success": False,
                "error": "'text' must be a non-empty string"
            }), 400
        
        # Filter PII
        result = pii_filter.filter(text, user_id)
        
        return jsonify({
            "success": True,
            "original_text": text,
            "filtered_text": result['sanitized_prompt'],
            "entities_removed": result['entities_removed'],
            "detection_strategy": result['detection_strategy'],
            "entities": result['entities'],
            "anonymization_details": result.get('anonymization_details', [])
        }), 200
        
    except Exception as e:
        print(f"Error filtering PII: {e}")
        return jsonify({
            "success": False,
            "error": f"Failed to filter PII: {str(e)}"
        }), 500

@app.route('/filter/simple', methods=['POST'])
def filter_pii_simple():
    """
    Simplified endpoint that only returns the filtered text
    
    Request Body:
    {
        "text": "Text containing PII..."
    }
    
    Response:
    {
        "success": true,
        "filtered_text": "..."
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'text' field in request body"
            }), 400
        
        text = data.get('text')
        
        if not text or not isinstance(text, str):
            return jsonify({
                "success": False,
                "error": "'text' must be a non-empty string"
            }), 400
        
        # Filter PII
        result = pii_filter.filter(text)
        
        return jsonify({
            "success": True,
            "filtered_text": result['sanitized_prompt']
        }), 200
        
    except Exception as e:
        print(f"Error filtering PII: {e}")
        return jsonify({
            "success": False,
            "error": f"Failed to filter PII: {str(e)}"
        }), 500

@app.route('/config', methods=['GET'])
def get_config():
    """Get current PII filter configuration"""
    import pii_config as config
    
    return jsonify({
        "detection_strategy": config.DETECTION_STRATEGY,
        "llm_enabled": config.LLM_CONFIG["enabled"],
        "llm_provider": config.LLM_CONFIG["provider"],
        "tokenization_enabled": config.ENABLE_TOKENIZATION,
        "presidio_threshold": config.PRESIDIO_CONFIG["score_threshold"]
    }), 200

if __name__ == '__main__':
    port = int(os.getenv('NER_API_PORT', 5000))
    print(f"=" * 60)
    print(f"Starting NER PII Filter API on port {port}")
    print(f"Detection Strategy: {pii_filter.detection_strategy}")
    print(f"=" * 60)
    app.run(host='0.0.0.0', port=port, debug=False)
