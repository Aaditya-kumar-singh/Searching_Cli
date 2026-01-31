# Hardening & Security Policy

This setup is configured for a **High-Security Research Environment**.
Strict adherence to these policies is mandatory.

## 1. Filesystem Sandboxing
*   **Workspace**: All agent activity must be confined to `%USERPROFILE%\Desktop\js\advanced_search_agent\`.
*   **Permissions**: The agent does not have Admin/Root access.
*   **Destructive Actions**: `del`, `rm`, `format`, `shutdown` are globally blocked.

## 2. Network Isolation
*   **Incoming**: Blocked (except local Gateway port).
*   **Outgoing**: 
    *   HTTP/HTTPS (80/443) -> Allowed
    *   Tor SOCKS (9050/9150) -> Allowed
    *   DNS (53) -> Allowed
    *   *All other ports DENIED.*

## 3. Tool Safety
*   **Timeouts**: All network requests have a strict 15-30s timeout.
*   **Output Caps**: text response truncated at 8000 chars.
*   **Shell Access**: Denied. The agent must use `tools/` JSON interfaces, not raw shell commands.

## 4. Operational Security (OPSEC)
*   **Tor Mode**: Must be enabled for sensitive queries.
*   **Logs**: Audit logs are localized.
*   **API Keys**: No external API keys are stored or used (Zero-Trust).

## 5. Safe Shell Wrapper
If command execution is absolutely necessary, use the wrapper:
`python sandbox/safe_shell.py <command>`
*   This wrapper enforces a whitelist (e.g., `grep`, `head`, `ls`) and blocks shell injection chars (`|`, `>`, `&&`).
