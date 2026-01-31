import json
import sys
import trafilatura

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        url = data.get("url")

        downloaded = trafilatura.fetch_url(url)
        
        if downloaded is None:
             print(json.dumps({"error": "Failed to fetch content"}))
             return

        text = trafilatura.extract(
            downloaded, 
            include_comments=False, 
            include_tables=True
        )
        
        if not text:
             print(json.dumps({"content": "No readable text found."}))
             return

        # Cap output for LLM context window safety
        clean = text[:8000]
        print(json.dumps({"content": clean}))

    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
