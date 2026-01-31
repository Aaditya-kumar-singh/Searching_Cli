import json
import sys
import os
from pypdf import PdfReader

def main():
    try:
        input_data = sys.stdin.read()
        if not input_data:
             print(json.dumps({"error": "No input"}))
             return

        data = json.loads(input_data)
        filepath = data.get("filepath")
        
        if not os.path.exists(filepath):
            print(json.dumps({"error": f"File not found: {filepath}"}))
            return

        _, ext = os.path.splitext(filepath)
        ext = ext.lower()
        
        content = ""
        
        if ext == '.pdf':
            try:
                reader = PdfReader(filepath)
                text_parts = []
                for page in reader.pages:
                    text_parts.append(page.extract_text())
                content = "\n".join(text_parts)
            except Exception as e:
                print(json.dumps({"error": f"PDF Error: {e}"}))
                return
        else:
            # Assume text/code
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(json.dumps({"error": f"Read Error: {e}"}))
                return

        # Cap output
        print(json.dumps({
            "filename": os.path.basename(filepath),
            "size": len(content),
            "content_preview": content[:10000] # 10k char limit
        }))

    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    main()
