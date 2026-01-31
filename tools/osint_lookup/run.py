from duckduckgo_search import DDGS
import json
import sys

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        target = data.get("target")
        scan_type = data.get("type", "general")
        
        query = ""
        if scan_type == "cve":
            query = f'"{target}" site:nvd.nist.gov OR site:cve.mitre.org OR site:exploit-db.com'
        elif scan_type == "github":
            query = f'site:github.com "{target}" (password OR secret OR key OR token)'
        else:
            query = f'"{target}" (leaked OR breach OR database)'

        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append({
                    "title": r.get("title"),
                    "link": r.get("href"),
                    "snippet": r.get("body")
                })

        print(json.dumps({
            "target": target,
            "type": scan_type,
            "results": results
        }))

    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
