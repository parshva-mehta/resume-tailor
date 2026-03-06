import httpx
from bs4 import BeautifulSoup


def scrape_job(url: str) -> str:
    """
    Fetch a job posting URL and return its readable text content.
    Strips scripts, styles, nav, header, and footer elements.
    Returns an empty string on any failure.
    """
    if not url or not url.strip():
        return ""

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }

        with httpx.Client(timeout=15.0, follow_redirects=True, headers=headers) as client:
            response = client.get(url)
            response.raise_for_status()
            html = response.text

    except httpx.HTTPStatusError as exc:
        print(f"[job_scraper] HTTP error fetching {url}: {exc.response.status_code}")
        return ""
    except httpx.RequestError as exc:
        print(f"[job_scraper] Request error fetching {url}: {exc}")
        return ""
    except Exception as exc:
        print(f"[job_scraper] Unexpected error fetching {url}: {exc}")
        return ""

    try:
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup(["script", "style", "nav", "header", "footer",
                          "aside", "form", "noscript", "iframe"]):
            tag.decompose()

        main_content = (
            soup.find("main")
            or soup.find("article")
            or soup.find(id="job-description")
            or soup.find(class_="job-description")
            or soup.find(class_="description")
            or soup.find(class_="content")
            or soup.body
            or soup
        )

        lines = [line.strip() for line in main_content.get_text(separator="\n").splitlines()]
        cleaned = "\n".join(line for line in lines if line)

        return cleaned

    except Exception as exc:
        print(f"[job_scraper] Error parsing HTML from {url}: {exc}")
        return ""
