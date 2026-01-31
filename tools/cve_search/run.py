import requests, json, sys

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        keyword = data.get("keyword")
        limit = data.get("limit", 5)

        url = f"https://cve.circl.lu/api/search/{keyword}"
        r = requests.get(url, timeout=10)

        results = []
        for cve in r.json().get("data", [])[:limit]:
            results.append({
                "id": cve.get("id"),
                "summary": cve.get("summary"),
                "cvss": cve.get("cvss")
            })

        print(json.dumps(results))
    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
