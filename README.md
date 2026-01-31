# Advanced Search Agent

This folder contains a custom, self-hosted search and scraping toolkit. IT allows you to search the web anonymously (via Tor) and scrape content without relying on expensive external APIs.

**⚠️ Disclaimer**: Scraping search engines violates their Terms of Service. Use this responsibly and at your own risk.

## Prerequisites

1.  **Python 3.8+**
2.  **Tor Browser / Tor Service** (For anonymous mode)

## Setup

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install & Run Tor**:
    *   **Windows**: Download the [Tor Browser](https://www.torproject.org/download/). Open it and connect to the Tor network.
    *   *Note*: The `tor_client.py` defaults to port `9050`. If you are using the Tor Browser, you might need to change this to `9150`.
    *   To check your port, look at Tor Browser Connection Settings -> Advanced -> SOCKS Port.
    *   Update `tor_client.py` if your port is different.

## Usage

### 1. Run the Search API
Start the local API server:
```bash
python search_api.py
```
It will start at `http://127.0.0.1:8000`.

### 2. Available Endpoints

*   **GET /search?q=query**: Searches DuckDuckGo (HTML version) and returns JSON results. Results are cached in `search_cache.json`.
*   **POST /scrape**: Scraps text content from a given URL.

### 3. Interactive CLI (Recommended)
This is the easiest way to use the agent.
```bash
python cli_search.py
```
Inside the shell:
*   `search <query>`: Search for something (e.g., `search Deepmind`).
*   `deep_search <query>`: Search, scrape top 3 pages, and save to a unique markdown file.
*   `scrape <url>`: Read the content of a page.
*   `tor`: Toggle anonymous Tor mode on/off.
*   `exit`: Quit the tool.

### 4. Using as a Library
You can import the `scraper` module in your own scripts:

```python
from scraper import SearchScraper

# Set use_tor=True if Tor is running
agent = SearchScraper(use_tor=True)
results = agent.search_duckduckgo("Deepmind AI")
print(results)
```

## Security & Hardening Notes

*   **User-Agent Rotation**: The scraper uses `fake-useragent` to rotate identity strings to avoid simple blocking.
*   **Tor Integration**: Requests are routed through SOCKS5, hiding your IP.
*   **Delays**: Random sleeps are added to humanize the traffic patterns.
