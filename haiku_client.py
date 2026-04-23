import requests

def generate_reply(prompt: str, api_key: str) -> str:
    url = "https://opencode.ai/zen/v1/responses"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-5.4-nano",
        "input": prompt
    }
    response = requests.post(url, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data["output"][0]["content"][0]["text"]
