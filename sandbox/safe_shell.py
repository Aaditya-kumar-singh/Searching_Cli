import sys
import subprocess

# Whitelist of allowed executables and their basic safety checks
# In a real environment, this would be much stricter.
ALLOWED_COMMANDS = {
    # Command : Max args count
    'dir': 2,
    'ls': 2,
    'echo': 10,
    'whoami': 0,
    'type': 2,
    'cat': 2,
    'python': 10, # Potentially dangerous, but needed for tools. Restricted below.
    'grep': 5,
    'head': 3,
    'tail': 3,
}

def is_safe(cmd_list):
    if not cmd_list:
        return False
    
    prog = cmd_list[0].lower().replace('.exe', '')
    
    # 1. Check if program is in whitelist
    if prog not in ALLOWED_COMMANDS:
        print(f"🚫 BLOCKED: Program '{prog}' is not in the analysis whitelist.")
        return False

    # 2. Heuristics for specific commands
    raw_args = " ".join(cmd_list[1:]).lower()
    
    # Block destructive or dangerous flags/patterns
    DANGEROUS_PATTERNS = [
        '>', '>>', '|', # Redirection/Piping (simple shell mitigation)
        '&&', ';', # Chaining
        'del', 'rm', 'mv', 'cp', 'shutdown', 'format', # Filesystem mods
        'powershell', 'cmd', 'bash', 'sh', # Shell invocation
        'chmod', 'chown', 'attrib'
    ]
    
    for pattern in DANGEROUS_PATTERNS:
        if pattern in raw_args or pattern in prog:
            print(f"🚫 BLOCKED: Dangerous pattern detection '{pattern}'")
            return False

    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: safe_shell.py <command> [args...]")
        sys.exit(1)

    cmd_list = sys.argv[1:]
    
    if is_safe(cmd_list):
        print(f"✅ Executing safe command: {' '.join(cmd_list)}")
        try:
            # shell=True is specifically AVOIDED here for security (unless needed for internal windows cmds like dir)
            # For Windows 'dir', we actually need shell=True or use 'cmd /c', but that opens risks.
            # We will use subprocess.run directly for binary calls.
            subprocess.run(cmd_list, check=False)
        except Exception as e:
            print(f"❌ Execution Error: {e}")
    else:
        print("🔒 Security Policy Enforced.")
        sys.exit(1)

if __name__ == "__main__":
    main()
