import requests
import time

def test_ollama_connection():
    # 1. Check the URL
    url = "http://localhost:11434/api/generate"
    model = "llama3.2"
    
    print(f"📡 Testing connection to: {url}")
    print(f"🧠 Target Model: {model}")
    print("-" * 40)

    # 2. Define a simple payload
    payload = {
        "model": model,
        "prompt": "Reply with exactly three words: 'Connection is successful'.",
        "stream": False
    }
    
    try:
        start_time = time.time()
        # 3. Send Request
        response = requests.post(url, json=payload)
        end_time = time.time()
        
        # 4. Analyze Response
        if response.status_code == 200:
            print("✅ SUCCESS: Server is reachable!")
            
            # Extract the actual text response
            try:
                data = response.json()
                answer = data.get("response", "").strip()
                print(f"🤖 Model Replied: \"{answer}\"")
                print(f"⏱️  Time taken: {end_time - start_time:.2f} seconds")
            except Exception as e:
                print(f"⚠️  Connected, but failed to parse JSON: {e}")
                
        elif response.status_code == 404:
            print("❌ ERROR (404): The model name might be wrong or not pulled yet.")
            print(f"   -> Run 'ollama pull {model}' in your terminal.")
            
        else:
            print(f"❌ ERROR: Server returned status code {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION REFUSED: Could not connect to localhost:11434.")
        print("   -> Is the Ollama app running?")
        print("   -> You should see the little llama icon in your Mac menu bar.")
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")

if __name__ == "__main__":
    test_ollama_connection()