# GROQ API Project

## Overview

This project is a Dockerized API that provides two main functionalities: retrieving a list of available models and executing GROQ queries. It is built using Python and Flask.

## Features

- Retrieve a list of available models.
- Execute GROQ queries and return results.
- Stream GROQ query responses.

## Project Structure

```
groq-api-project
├── src
│   ├── __init__.py
│   ├── controllers
│   │   ├── __init__.py
│   │   ├── models_controller.py
│   │   └── query_controller.py
│   ├── routes
│   │   ├── __init__.py
│   │   ├── models_routes.py
│   │   └── query_routes.py
│   ├── services
│   │   ├── __init__.py
│   │   └── groq_service.py
│   └── types
│       └── __init__.py
├── app.py
├── test_groq.py
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Docker and Docker Compose (for containerized setup)
- Python 3.10+ (for local development)
- pip package manager
- Groq API Key

### Installation

#### Option 1: Using Docker Compose

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd groq-api-project
   ```

2. Create a `.env` file from `.env.example`:
   ```bash
   cp .env.example .env
   ```

3. Update the `.env` file with your GROQ API key:
   ```bash
   GROQ_API_KEY=your_actual_api_key_here
   ```

4. Build the Docker image:
   ```bash
   docker-compose build
   ```

5. Start the application:
   ```bash
   docker-compose up
   ```

The API will be available at `http://localhost:15001`

#### Option 2: Local Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd groq-api-project
   ```

2. Create a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```

4. Update the `.env` file with your GROQ API key.

5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

6. Test the API connection (optional):
   ```bash
   python test_groq.py
   ```

7. Run the application:
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:15001`

## Usage

### Get Available Models

Send a GET request to `/api/models`:

```bash
curl http://localhost:15001/api/models
```

Response:
```json
{
  "success": true,
  "models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", ...]
}
```

### Execute a Query

Send a POST request to `/api/query` with the model and query in the request body:

```bash
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "What is the capital of France?"
  }'
```

Response:
```json
{
  "success": true,
  "response": "The capital of France is Paris."
}
```

### Stream a Query Response

Send a POST request to `/api/query/stream` for Server-Sent Events (SSE) streaming:

```bash
curl -X POST http://localhost:15001/api/query/stream \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "Tell me a short story."
  }'
```

## Environment Variables

Create a `.env` file in the root directory with the following variables:

- `GROQ_API_KEY`: Your Groq API key (required)
- `FLASK_ENV`: Set to `development` or `production` (default: development)
- `PORT`: Port number for the server (default: 15001)

## API Endpoints

| Endpoint | Method | Description | Request Body |
|----------|--------|-------------|--------------|
| `/api/models` | GET | Get list of available models | N/A |
| `/api/query` | POST | Execute a query | `{ "model": "string", "query": "string" }` |
| `/api/query/stream` | POST | Stream query response | `{ "model": "string", "query": "string" }` |

## Testing

Run the test script to verify the Groq API connection:

```bash
python test_groq.py
```

This will test:
- API key validation
- Model listing
- Simple query execution
- Streaming functionality

## Dependencies

- **Flask** (2.3.3): Web framework for building the API
- **python-dotenv** (1.0.0): Load environment variables from `.env` file
- **groq** (0.13.0): Official Groq SDK for Python
- **requests** (2.31.0): HTTP library for making requests
- **gunicorn** (21.2.0): WSGI HTTP Server for production deployment

## Production Deployment

For production deployment, use Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:15001 app:app
```

Or update the Dockerfile CMD to:
```dockerfile
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:15001", "app:app"]
```

## Troubleshooting

### API Key Issues
- Ensure your `.env` file contains a valid `GROQ_API_KEY`
- The API key should start with `gsk_`

### Port Conflicts
- If port 15001 is already in use, change the `PORT` environment variable in `.env` and `docker-compose.yml`

### Model Errors
- Some models like `whisper-large-v3` are for speech-to-text, not chat completions
- Use models like `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, or `qwen/qwen3-32b` for chat

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License.