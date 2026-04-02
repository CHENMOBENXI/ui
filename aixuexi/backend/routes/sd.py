import requests
import json

url = "https://api.deepseek.com/v1/chat/completions"
api_key = "sk-98c728bf43274d63b96cfe4d319da040"  # 请务必替换成您的真实API密钥

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# 一个最简单的请求体
data = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "user", "content": "Hello"}
    ]
}

try:
    response = requests.post(url, headers=headers, json=data, timeout=30)
    print(f"状态码: {response.status_code}")
    print("响应头:", response.headers)
    print("响应体:", response.text)  # 这里包含了最关键的服务器返回信息
    # 尝试解析JSON，如果失败则直接打印文本
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        pass
except requests.exceptions.RequestException as e:
    print(f"请求失败: {e}")