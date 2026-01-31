import sys
import os
import requests
import importlib.util

def check_python_modules():
    required = ['requests', 'bs4', 'duckduckgo_search', 'trafilatura', 'pypdf']
    missing = []
    for pkg in required:
        if importlib.util.find_spec(pkg) is None:
            missing.append(pkg)
    
    if missing:
        print(f"❌ Missing Python modules: {', '.join(missing)}")
        print("   Run: pip install " + " ".join(missing))
        return False
    print("✅ Python modules installed.")
    return True

def check_tor():
    # Check default ports
    ports = [9050, 9150]
    found = False
    for port in ports:
        try:
             # Just check if port is open
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', port))
            if result == 0:
                print(f"✅ Tor found listening on port {port}")
                found = True
                break
            sock.close()
        except:
            pass
    
    if not found:
        print("⚠️  Tor does not seem to be running (Ports 9050/9150 closed).")
        print("    'tor_fetch' tool will fail unless you open Tor Browser.")
        return False
    return True

def check_tools_dir():
    base = "tools"
    expected = ["web_search_ddg", "scrape_web", "tor_fetch", "osint_lookup", "analyze_file"]
    
    all_good = True
    for tool in expected:
        path = os.path.join(base, tool)
        if not os.path.isdir(path):
            print(f"❌ Missing tool directory: {path}")
            all_good = False
        else:
            if not os.path.exists(os.path.join(path, "tool.json")):
                 print(f"❌ Missing tool.json in {tool}")
                 all_good = False
            if not os.path.exists(os.path.join(path, "run.py")):
                 print(f"❌ Missing run.py in {tool}")
                 all_good = False
    
    if all_good:
        print("✅ All tool definitions verified.")
    return all_good

def main():
    print("🕵️‍♀️ OpenClaw Advanced Agent - System Check\n")
    m = check_python_modules()
    t = check_tools_dir()
    tr = check_tor()
    
    print("\n" + "="*30)
    if m and t:
        print("🚀 SYSTEM READY. You can start your agent.")
        if not tr:
            print("   (Note: Tor features will be unavailable until you start Tor)")
    else:
        print("🛑 SYSTEM NOT READY. Please fix errors above.")

if __name__ == "__main__":
    main()
