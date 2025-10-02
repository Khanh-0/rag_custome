import requests

resp = requests.post("http://127.0.0.1:8000/ask", json={"query": "đường bộ do bên nào quản lý?"})
print(resp.json())
