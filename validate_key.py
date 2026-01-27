import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")
base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

print(f"Testing API Key: {api_key[:10]}...{api_key[-4:] if api_key else ''}")
print(f"Base URL: {base_url}")

if not api_key:
    print("❌ Error: OPENROUTER_API_KEY not found in environment.")
    exit(1)

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

data = {
    "model": "nvidia/nemotron-3-nano-30b-a3b:free",
    "messages": [{"role": "user", "content": "Hi"}],
    "max_tokens": 5
}

try:
    response = requests.post(f"{base_url}/chat/completions", headers=headers, json=data)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print("\n✅ Success! The API key is valid.")
    elif response.status_code == 401:
        print("\n❌ Authentication Failed. The API Key is invalid or expired.")
    else:
        print(f"\n⚠️ Unexpected Error: {response.status_code}")

except Exception as e:
    print(f"\n❌ Connection Error: {e}")
