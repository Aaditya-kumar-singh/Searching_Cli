from duckduckgo_search import DDGS
import json, sys

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        query_val = data.get("query")
        
        # dorking github via DDG
        query = f"site:github.com {query_val} exploit"

        results = []
        with DDGS() as ddgs:
            ddg_gen = ddgs.text(query, max_results=5)
            for r in ddg_gen:
                results.append({
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "snippet": r.get("body")
                })

        print(json.dumps(results))
    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
