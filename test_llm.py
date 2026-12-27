import requests

url = "http://127.0.0.1:8080/v1/chat/completions"

data = {
    "messages": [
        {
            "role": "user",
            "content": "Hello Qwen! Please introduce yourself in one sentence."
        }
    ],
    "temperature": 0.7,
    "max_tokens": 100
}

response = requests.post(url, json=data)

result = response.json()

print(result["choices"][0]["message"]["content"])