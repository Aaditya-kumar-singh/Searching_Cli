from duckduckgo_search import DDGS
import json
import sys

def main():
    try:
        # Read JSON from stdin
        input_data = sys.stdin.read()
        if not input_data:
            print(json.dumps({"error": "No input provided"}))
            return 
            
        data = json.loads(input_data)
        query = data.get("query")
        max_results = data.get("max_results", 5)

        if not query:
            print(json.dumps({"error": "Query required"}))
            return

        results = []
        with DDGS() as ddgs:
            # text() returns generator
            search_gen = ddgs.text(query, max_results=max_results)
            for r in search_gen:
                results.append({
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "snippet": r.get("body")
                })

        print(json.dumps(results[:max_results]))
        
    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
