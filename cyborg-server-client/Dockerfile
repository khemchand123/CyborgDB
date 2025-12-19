FROM python:3.13-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirement.txt .
RUN pip install --no-cache-dir -r requirement.txt

# Copy application files
COPY pii_lookup_api.py .
COPY create_dictionary.py .
COPY dictionary_key.bin* ./

# Expose API port
EXPOSE 5555

# Run the API
CMD ["python", "pii_lookup_api.py"]
