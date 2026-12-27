import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src import config

def get_session():
    """Return a requests Session that retries temporary failures with exponential backoff."""
    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    
    session = requests.Session()
    session.mount("https://", adapter)
    session.headers.update({"User-Agent": config.USER_AGENT})
    return session