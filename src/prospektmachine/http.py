import requests


class HttpClient:
    def get_text(self, url: str) -> str:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        return r.text
