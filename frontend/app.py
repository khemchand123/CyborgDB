from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import os
import json
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cyborg-db-hackathon-2025'

# Enable CORS for all routes
CORS(app)

# API ENDPOINTS (Update these with your actual endpoints)
CYBORG_PRIMARY_API = "http://your-primary-api.com/v1/cyborg-search"
CYBORG_SECONDARY_API = "http://your-secondary-api.com/v2/cyborg-search"

def call_cyborg_api(query, model, api_mode="primary"):
    """
    Call CyborgDB API based on toggle mode
    For now, returns mock data. Replace with actual API calls.
    """
    
    print(f"🚀 Calling {api_mode.upper()} API")
    print(f"📝 Query: {query}")
    print(f"🤖 Model: {model}")
    
    # Mock response - replace with actual API call
    mock_response = {
        "analysis": f"Analysis using {model} in {api_mode} mode:",
        "implementation": f"""# CyborgDB Implementation Example
from cyborgdb import EncryptedVectorDB

# Initialize encrypted vector database
db = EncryptedVectorDB(
    encryption_key="your-secure-key",
    dimension=768,
    index_type="HNSW"
)

# Insert encrypted vectors
embeddings = model.encode(documents)
db.insert_encrypted(
    vectors=embeddings,
    metadata=metadata,
    encryption_level="AES-256-GCM"
)

# Perform encrypted search
results = db.search_encrypted(
    query_vector=query_embedding,
    top_k=10
)
""",
        "key_points": [
            "Sub-millisecond encrypted queries at billion-vector scale",
            "Encryption-in-use for vector search - data never decrypted",
            "No security vs performance trade-off",
            "Cryptographic isolation between tenants",
            "HIPAA/PCI-DSS/SOC2 compliant by design"
        ],
        "security_features": [
            "End-to-end encryption for all vector operations",
            "Zero-knowledge architecture",
            "Cryptographic audit trails",
            "Multi-tenant isolation with separate encryption keys"
        ],
        "performance_metrics": {
            "query_latency": "0.8ms",
            "vectors_searched": "1.2B",
            "encryption_overhead": "negligible",
            "throughput": "10K QPS"
        }
    }
    
    return {
        "status": "success",
        "api_mode": api_mode,
        "model": model,
        "prompt": query,
        "response": mock_response
    }

@app.route('/')
@app.route('/cyborg_portal')
@app.route('/cyborg_portal/')
def index():
    """Main page - CyborgDB Portal"""
    with open('index.html', 'r', encoding='utf-8') as file:
        template = file.read()
    return render_template_string(template)

@app.route('/demo')
def demo():
    """Demo - Redirect to YouTube video"""
    from flask import redirect
    return redirect('https://www.youtube.com/watch?v=dQw4w9WgXcQ')

@app.route('/analyze')
@app.route('/cyborg_portal/analyze')
def analyze():
    """Results page"""
    with open('result.html', 'r', encoding='utf-8') as file:
        template = file.read()
    return render_template_string(template)

@app.route('/api/v1/cyborg-primary', methods=['POST'])
def api_primary():
    """Primary API endpoint"""
    try:
        data = request.get_json()
        query = data.get('prompt', '')
        model = data.get('model', 'groq-mixtral-8x7b')
        
        if not query:
            return jsonify({'status': 'error', 'error': 'Query is required'}), 400
        
        response = call_cyborg_api(query, model, api_mode="primary")
        return jsonify(response)
    except Exception as e:
        print(f"❌ Error in primary API: {str(e)}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/v2/cyborg-secondary', methods=['POST'])
def api_secondary():
    """Secondary API endpoint"""
    try:
        data = request.get_json()
        query = data.get('prompt', '')
        model = data.get('model', 'groq-mixtral-8x7b')
        
        if not query:
            return jsonify({'status': 'error', 'error': 'Query is required'}), 400
        
        response = call_cyborg_api(query, model, api_mode="secondary")
        return jsonify(response)
    except Exception as e:
        print(f"❌ Error in secondary API: {str(e)}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/cyborgdb/upload_attachment', methods=['POST'])
def upload_attachment_api():
    """Proxy endpoint for upload attachment API"""
    try:
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'error': 'No file provided'}), 400
        
        file = request.files['file']
        document_type = request.form.get('document_type', 'other')
        user_id = request.form.get('user_id', 'guest_user')
        
        if file.filename == '':
            return jsonify({'status': 'error', 'error': 'No file selected'}), 400
        
        print(f"📤 Upload Attachment API called - File: {file.filename}, Doc Type: {document_type}, User: {user_id}")
        
        # Prepare the file for upload
        files = {'file': (file.filename, file.stream, file.content_type)}
        data = {'document_type': document_type, 'user_id': user_id}
        
        # Call the actual API
        response = requests.post(
            'https://backend.lehana.in/cyborgdb/upload_attachment',
            files=files,
            data=data,
            timeout=60
        )
        
        print(f"📡 API Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Upload successful: {result}")
            return jsonify(result)
        else:
            print(f"❌ API error: {response.status_code}")
            print(f"📄 Response body: {response.text[:500]}")  # First 500 chars
            
            # Try to parse JSON error
            try:
                error_data = response.json()
                error_msg = error_data.get('error', f'Backend returned {response.status_code}')
            except:
                error_msg = response.text[:200] if response.text else f'Backend returned {response.status_code}'
            
            return jsonify({
                'status': 'error', 
                'error': error_msg,
                'backend_status': response.status_code
            }), response.status_code
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return jsonify({
            'status': 'error',
            'error': 'Request timeout - upload took too long',
            'details': 'The API server did not respond within 60 seconds'
        }), 504
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': 'Cannot connect to API server',
            'details': 'The API server at backend.lehana.in is not reachable. Please check if the server is running.'
        }), 503
    except Exception as e:
        print(f"❌ Error in upload attachment API: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/cyborgdb/insert', methods=['POST'])
def insert_api():
    """Proxy endpoint for insert dictionary API"""
    try:
        data = request.get_json()
        dict_data = data.get('dict', [])
        user_id = data.get('user_id', 'guest_user')
        
        if not dict_data:
            return jsonify({'status': 'error', 'error': 'Dictionary data is required'}), 400
        
        print(f"📚 Insert Dictionary API called - Items: {len(dict_data)}, User: {user_id}")
        
        # Call the actual API
        response = requests.post(
            'https://backend.lehana.in/cyborgdb/insert',
            headers={'Content-Type': 'application/json'},
            json={'dict': dict_data, 'user_id': user_id},
            timeout=60
        )
        
        print(f"📡 API Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Insert successful")
            return jsonify(result)
        else:
            print(f"❌ API error: {response.status_code}")
            error_msg = response.text if response.text else f'API returned status {response.status_code}'
            return jsonify({'status': 'error', 'error': error_msg}), response.status_code
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return jsonify({
            'status': 'error',
            'error': 'Request timeout - insert took too long',
            'details': 'The API server did not respond within 60 seconds'
        }), 504
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': 'Cannot connect to API server',
            'details': 'The API server at backend.lehana.in is not reachable. Please check if the server is running.'
        }), 503
    except Exception as e:
        print(f"❌ Error in insert API: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/v1/upload-document', methods=['POST'])
def upload_document():
    """Dummy file upload endpoint"""
    try:
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'status': 'error', 'error': 'No file selected'}), 400
        
        print(f"📄 File received: {file.filename}")
        print(f"📊 File size: {len(file.read())} bytes")
        
        # Dummy response - file processing simulation
        return jsonify({
            'status': 'success',
            'message': 'File uploaded successfully (dummy API)',
            'filename': file.filename,
            'file_id': f"cyborg_{hash(file.filename) % 100000}",
            'processed': True,
            'vectors_generated': 1024,
            'encrypted': True
        })
    except Exception as e:
        print(f"❌ Error in file upload: {str(e)}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/cyborgdb/models', methods=['GET'])
def get_models():
    """Proxy endpoint to fetch models from ngrok API"""
    try:
        print("🤖 Fetching models from ngrok API...")
        
        # Fetch models from the ngrok API
        response = requests.get(
            'https://7a3aef722370.ngrok-free.app/api/models',
            headers={'ngrok-skip-browser-warning': 'true'},
            timeout=10
        )
        
        print(f"📡 Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Models fetched: {data}")
            return jsonify(data)
        else:
            print(f"❌ Failed to fetch models: {response.status_code}")
            return jsonify({'status': 'error', 'error': f'API returned status {response.status_code}'}), response.status_code
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return jsonify({'status': 'error', 'error': 'Request timeout'}), 504
    except Exception as e:
        print(f"❌ Error fetching models: {str(e)}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/cyborgdb/search_attachment', methods=['POST'])
def search_attachment_api():
    """Proxy endpoint for search attachment API"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        document_type = data.get('document_type', '')
        user_id = data.get('user_id', 'guest_user')
        
        if not text:
            return jsonify({'status': 'error', 'error': 'Text is required'}), 400
        
        print(f"🔍 Search Attachment API called - Text: {text[:50]}..., Doc Type: {document_type}, User: {user_id}")
        
        # Call the actual API
        response = requests.post(
            'https://backend.lehana.in/cyborgdb/search_attachment',
            headers={'Content-Type': 'application/json'},
            json={
                'text': text,
                'document_type': document_type,
                'user_id': user_id
            },
            timeout=60  # Increased timeout for slow backend
        )
        
        print(f"📡 API Response status: {response.status_code}")
        
        if response.status_code == 200:
            # Return PDF content
            print(f"✅ Search successful, returning PDF")
            return response.content, 200, {
                'Content-Type': 'application/pdf',
                'Content-Disposition': f'attachment; filename="search_result.pdf"'
            }
        else:
            print(f"❌ API error: {response.status_code}")
            error_msg = response.text if response.text else f'API returned status {response.status_code}'
            return jsonify({'status': 'error', 'error': error_msg}), response.status_code
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return jsonify({
            'status': 'error', 
            'error': 'Request timeout - search took too long',
            'details': 'The API server did not respond within 60 seconds'
        }), 504
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': 'Cannot connect to API server',
            'details': 'The API server at backend.lehana.in is not reachable. Please check if the server is running.'
        }), 503
    except Exception as e:
        print(f"❌ Error in search attachment API: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/cyborgdb/query', methods=['POST'])
def query_api():
    """Proxy endpoint for main query API"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        model = data.get('model', 'llama-3.3-70b-versatile')
        user_id = data.get('user_id', 'guest_user')
        
        if not query:
            return jsonify({'status': 'error', 'error': 'Query is required'}), 400
        
        print(f"🔍 Query API called - Model: {model}, Query: {query[:50]}..., User: {user_id}")
        
        # Call the ngrok API (same as models API)
        response = requests.post(
            'https://7a3aef722370.ngrok-free.app/api/query',
            headers={
                'Content-Type': 'application/json',
                'ngrok-skip-browser-warning': 'true'
            },
            json={
                'model': model,
                'query': query,
                'user_id': user_id
            },
            timeout=60  # Increased timeout for slow backend
        )
        
        print(f"📡 API Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Query successful")
            return jsonify(result)
        elif response.status_code == 404:
            print(f"❌ API endpoint not found on backend server")
            return jsonify({
                'status': 'error',
                'error': 'Query API endpoint not found on backend server',
                'details': 'The /cyborgdb/api/query endpoint does not exist. Please contact backend team to verify the correct endpoint path.',
                'success': False
            }), 404
        else:
            print(f"❌ API error: {response.status_code}")
            return jsonify({'status': 'error', 'error': f'API returned status {response.status_code}'}), response.status_code
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return jsonify({
            'status': 'error', 
            'error': 'Request timeout - query took too long',
            'success': False,
            'details': 'The API server did not respond within 60 seconds'
        }), 504
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': 'Cannot connect to API server',
            'success': False,
            'details': 'The API server at backend.lehana.in is not reachable. Please check if the server is running.'
        }), 503
    except Exception as e:
        print(f"❌ Error in query API: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e),
            'success': False
        }), 500

if __name__ == '__main__':
    print("🚀 Starting CyborgDB Application...")
    print("📍 Portal: http://localhost:7000/cyborgdb")
    print("📍 Direct: http://localhost:7000")
    print("🔗 API Endpoints:")
    print("   - /api/cyborgdb/upload_attachment")
    print("   - /api/cyborgdb/search_attachment")
    print("   - /api/cyborgdb/insert")
    print("   - /api/cyborgdb/query")
    print("   - /api/cyborgdb/models")
    app.run(debug=True, host='0.0.0.0', port=7000)
