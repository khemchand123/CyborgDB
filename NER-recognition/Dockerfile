FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_lg

# Copy application code
COPY . .

# Expose port for API service
EXPOSE 5000

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV NER_API_PORT=5000

# Run Flask API
CMD ["python", "ner_api.py"]
