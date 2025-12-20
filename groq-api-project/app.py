import os
from flask import Flask
from dotenv import load_dotenv
from src.routes.models_routes import set_models_routes
from src.routes.query_routes import set_query_routes

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)

# Configure app
app.config['JSON_SORT_KEYS'] = False

# Initialize routes
set_models_routes(app)
set_query_routes(app)

# Get port from environment or use default
PORT = int(os.getenv("PORT", 3000))

if __name__ == '__main__':
    print(f"Server is running on port {PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=os.getenv("FLASK_ENV") == "development")
