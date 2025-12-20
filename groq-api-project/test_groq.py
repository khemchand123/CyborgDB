#!/usr/bin/env python3
"""
Simple test script to verify Groq API functionality
"""
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("ERROR: GROQ_API_KEY environment variable not set")
    exit(1)

print("✓ API Key loaded")

# Initialize Groq client
try:
    client = Groq(api_key=api_key)
    print("✓ Groq client initialized")
except Exception as e:
    print(f"✗ Error initializing Groq client: {e}")
    exit(1)

# Test 1: Get available models
print("\n--- Test 1: Get Available Models ---")
try:
    models = client.models.list()
    model_ids = [model.id for model in models.data]
    print(f"✓ Available models ({len(model_ids)} total)")
    
    # Filter for chat models (exclude whisper and other non-chat models)
    chat_models = [m for m in model_ids if 'whisper' not in m.lower() and 'guard' not in m.lower()]
    print(f"✓ Chat models: {chat_models[:5]}...")  # Show first 5
except Exception as e:
    print(f"✗ Error fetching models: {e}")
    exit(1)

# Test 2: Execute a simple query
print("\n--- Test 2: Execute a Simple Query ---")
try:
    if chat_models:
        model = chat_models[0]  # Use first available chat model
        print(f"Using model: {model}")
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "What is 2+2? Answer in one sentence."}],
            max_tokens=100
        )
        answer = response.choices[0].message.content
        print(f"✓ Query response: {answer}")
    else:
        print("✗ No chat models available")
        exit(1)
except Exception as e:
    print(f"✗ Error executing query: {e}")
    exit(1)

# Test 3: Stream a query response
print("\n--- Test 3: Stream a Query Response ---")
try:
    print("Streaming response: ", end="", flush=True)
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "Count from 1 to 5"}],
        max_tokens=100,
        stream=True
    )
    
    full_response = ""
    for chunk in stream:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="", flush=True)
            full_response += content
    
    print("\n✓ Streaming completed")
except Exception as e:
    print(f"\n✗ Error streaming query: {e}")
    exit(1)

print("\n✓✓✓ All tests passed! ✓✓✓")
print(f"\nYou can now run the Flask app with: python app.py")
