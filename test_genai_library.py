"""
Test script to verify Google GenAI library is working correctly
"""
import os
from google import genai

# Check API key
API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    print("Error: GEMINI_API_KEY environment variable not set")
    print("\nTo set it, run:")
    print("  export GEMINI_API_KEY='your-api-key-here'")
    exit(1)

print("Testing Google GenAI library...")
print(f"API Key found: {API_KEY[:10]}...")

# Create client
client = genai.Client(api_key=API_KEY)
print("✓ Client created successfully")

# Test simple generate content
try:
    print("\nTesting simple content generation...")
    response = client.models.generate_content(
        model="gemini-2.0-flash-exp",
        contents="Say 'Hello from Gemini!' in one sentence",
    )
    print(f"✓ Response received: {response.text}")
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

print("\n" + "="*60)
print("✓ All tests passed! Library is working correctly.")
print("You can now run the batch sentiment analysis scripts.")
print("="*60)
