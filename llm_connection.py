
import requests


def ask_qwen(message):

    url = "http://127.0.0.1:8080/v1/chat/completions"

    data = {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful university student service assistant. Answer students politely and clearly."
            },
            {
                "role": "user",
                "content": message
            }
        ],
        "temperature": 0.3,
        "max_tokens": 200
    }

    response = requests.post(url, json=data, timeout=120)

    response.raise_for_status()

    result = response.json()

    return result["choices"][0]["message"]["content"]


# Test the connection
if __name__ == "__main__":
    answer = ask_qwen("Hello! What can you help me with?")
    print("Qwen says:")
    print(answer)
