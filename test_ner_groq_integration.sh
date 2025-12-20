#!/bin/bash
# Test script for NER + Groq API integration

echo "============================================"
echo "Testing NER + Groq API Integration"
echo "============================================"
echo ""

echo "Test 1: Query with PII (name, email, phone)"
echo "-------------------------------------------"
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "Hi, I am Rajesh Kumar. My email is rajesh.k@techcorp.com and phone is 9876543210. Can you help me understand machine learning?"
  }' 2>/dev/null | jq '{
    original_query,
    filtered_query,
    entities_removed: .ner_metadata.entities_removed,
    detection_strategy: .ner_metadata.detection_strategy,
    response: .response[:200]
  }'

echo ""
echo ""
echo "Test 2: Query without PII"
echo "-------------------------------------------"
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "What is the capital of France?"
  }' 2>/dev/null | jq '{
    original_query,
    filtered_query,
    entities_removed: .ner_metadata.entities_removed,
    response: .response[:100]
  }'

echo ""
echo ""
echo "Test 3: Query with skip_ner flag"
echo "-------------------------------------------"
curl -X POST http://localhost:15001/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "query": "My name is John Doe",
    "skip_ner": true
  }' 2>/dev/null | jq '{
    original_query,
    filtered_query,
    ner_skipped: .ner_metadata.skipped,
    response: .response[:100]
  }'

echo ""
echo "============================================"
echo "All tests completed!"
echo "============================================"
