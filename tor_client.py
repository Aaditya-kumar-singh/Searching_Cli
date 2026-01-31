import requests
import socks
import socket
import logging
from fake_useragent import UserAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TorClient:
    def __init__(self, tor_proxy="127.0.0.1:9050", control_port=9051):
        self.tor_proxy = tor_proxy
        self.control_port = control_port
        self.session = None
        self.ua = UserAgent()

    def get_session(self):
        """
        Creates a requests session routed through the Tor SOCKS proxy.
        """
        session = requests.Session()
        
        # Parse proxy host and port
        try:
            proxy_host, proxy_port = self.tor_proxy.split(':')
            proxy_port = int(proxy_port)
        except ValueError:
            logger.error("Invalid Tor proxy format. Use 'host:port'")
            return None

        # Set the SOCKS proxy
        session.proxies = {
            'http': f'socks5h://{self.tor_proxy}',
            'https': f'socks5h://{self.tor_proxy}'
        }

        # Randomize User-Agent for every session creation
        session.headers.update({
            'User-Agent': self.ua.random
        })

        self.session = session
        return session

    def check_connection(self):
        """
        Verifies if the Tor connection is working by checking the IP address.
        """
        if not self.session:
            self.get_session()

        try:
            # Check current IP (should be different from real IP)
            r = self.session.get("http://httpbin.org/ip", timeout=10)
            if r.status_code == 200:
                logger.info(f"Connected to Tor. Visible IP: {r.json()['origin']}")
                return True
        except Exception as e:
            logger.error(f"Failed to connect to Tor: {e}")
            logger.error("Make sure the Tor service/browser is running and listening on port 9050 (or 9150 for Tor Browser).")
            return False
        return False

    def renew_identity(self):
        """
        sends a signal to the Tor control port to request a new identity (new IP).
        Requires 'stem' library and proper control port configuration.
        """
        from stem import Signal
        from stem.control import Controller

        try:
            with Controller.from_port(port=self.control_port) as controller:
                controller.authenticate()  # May need password if configured
                controller.signal(Signal.NEWNYM)
                logger.info("New Tor identity requested.")
        except Exception as e:
            logger.warning(f"Could not switch Tor identity (Control Port issue?): {e}")

if __name__ == "__main__":
    # Test execution
    client = TorClient()
    if client.check_connection():
        print("Tor is active!")
    else:
        print("Tor is NOT active. Please ensure Tor service is running.")
