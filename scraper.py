import logging
import time
import random
import trafilatura
from duckduckgo_search import DDGS
from tor_client import TorClient

logger = logging.getLogger(__name__)

class SearchScraper:
    def __init__(self, use_tor=True):
        self.tor_client = TorClient() if use_tor else None
        self.session = self.tor_client.get_session() if use_tor else None
        self.use_tor = use_tor

    def search_duckduckgo(self, query, max_results=10):
        """
        Uses duckduckgo_search library with robust fallback strategies.
        Tries 'api' -> 'html' -> 'lite' backends to avoid rate limits.
        """
        results = []
        backends = ['api', 'html', 'lite']
        
        for backend in backends:
            try:
                logger.info(f"Searching: '{query}' (Backend: {backend})...")
                
                with DDGS() as ddgs:
                    # 'text' method returns a generator
                    search_gen = ddgs.text(query, max_results=max_results, backend=backend)
                    
                    found_any = False
                    for r in search_gen:
                        found_any = True
                        results.append({
                            'title': r.get('title', 'No Title'),
                            'link': r.get('href', r.get('url', '')),
                            'snippet': r.get('body', r.get('snippet', '')),
                            'source': f'DuckDuckGo ({backend})'
                        })
                    
                    if found_any:
                        logger.info(f"✅ Found {len(results)} results with '{backend}' backend.")
                        return results # Success!
                        
            except Exception as e:
                logger.warning(f"⚠️ Backend '{backend}' failed: {e}")
                # Continue to next backend
                continue
                
        logger.error("❌ All search backends failed.")    
        return results

    def scrape_page_content(self, url):
        """
        Visits a specific URL and returns the text content using Trafilatura.
        This provides high-quality article extraction.
        """
        try:
            # Random sleep to mimic human behavior
            time.sleep(random.uniform(0.5, 2.0))
            
            # Fetch content
            # If using Tor, we fetch the HTML manually first
            html_content = None
            
            if self.session:
                resp = self.session.get(url, timeout=15)
                resp.raise_for_status()
                html_content = resp.text
            else:
                # Let Trafilatura handle fetching if no special session needed
                downloaded = trafilatura.fetch_url(url)
                if downloaded:
                    html_content = downloaded
            
            if not html_content:
                return "Failed to retrieve page content."

            # Extract content
            text = trafilatura.extract(
                html_content, 
                include_comments=False, 
                include_tables=True, 
                no_fallback=False
            )
            
            if not text:
                return "No main content found (cleanup might have been too aggressive)."
                
            return text
            
        except Exception as e:
            logger.error(f"Failed to scrape content from {url}: {e}")
            return f"Error retrieving content: {str(e)}"

if __name__ == "__main__":
    # Test
    scraper = SearchScraper(use_tor=False)
    print("Searching...")
    res = scraper.search_duckduckgo("OpenClaw agent")
    for r in res:
        print(f"- {r['title']}")

