#!/bin/bash

echo "Starting PII Lookup API services..."
cd cyborg-server-client
docker compose up -d
cd ..

echo "Waiting for services to be ready..."
sleep 10

echo "Starting NER Recognition service..."
cd NER-recognition
docker compose up -d
cd ..

echo ""
echo "✅ All services started!"
echo ""
echo "Services running:"
echo "  - PostgreSQL: localhost:5430"
echo "  - CyborgDB: localhost:8000"
echo "  - PII Lookup API: localhost:5555"
echo "  - NER Recognition (pii-filter): accessible via shared network"
echo ""
echo "To view logs:"
echo "  docker logs pii-lookup-api"
echo "  docker logs pii-filter"
echo ""
echo "To stop all services:"
echo "  cd cyborg-server-client && docker-compose down && cd .."
echo "  cd NER-recognition && docker-compose down && cd .."
