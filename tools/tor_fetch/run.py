import requests
import json
import sys

# Standard Tor SOCKS ports:
# 9050 = Service
# 9150 = Browser
proxies = {
    "http": "socks5h://127.0.0.1:9150",
    "https": "socks5h://127.0.0.1:9150"
}

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        url = data.get("url")

        # Try Browser port first (most common for Windows users)
        try:
            r = requests.get(url, proxies=proxies, timeout=30)
        except requests.exceptions.ConnectionError:
            # Fallback to Service port if Browser port fails
            fallback_proxies = {
                "http": "socks5h://127.0.0.1:9050",
                "https": "socks5h://127.0.0.1:9050"
            }
            r = requests.get(url, proxies=fallback_proxies, timeout=30)

        content = r.text[:8000]
        print(json.dumps({"content": content}))

    except Exception as e:
        print(json.dumps({"error": f"Tor Fetch Error: {str(e)}. (Ensure Tor Browser is open)"}))

if __name__ == "__main__":
    main()
