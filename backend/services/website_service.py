
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser
from datetime import datetime, timezone
from pathlib import Path
import json
import time

import requests
from bs4 import BeautifulSoup


# ==============================
# CONFIGURATION
# ==============================

BASE_URL = "https://grdedu.in/"

ALLOWED_DOMAINS = {
    "grdedu.in",
    "www.grdedu.in"
}

MAX_PAGES = 60
REQUEST_DELAY = 1.5
REQUEST_TIMEOUT = 20

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "knowledge"
OUTPUT_FILE = OUTPUT_DIR / "website_content.jsonl"

HEADERS = {
    "User-Agent": "GRDAdmissionAssistant/1.0"
}


# ==============================
# URL VALIDATION
# ==============================

def is_allowed_url(url):
    parsed = urlparse(url)

    return (
        parsed.scheme in ("http", "https")
        and parsed.netloc.lower() in ALLOWED_DOMAINS
    )


def normalize_url(url):
    url = urldefrag(url).url
    parsed = urlparse(url)

    # Remove trailing slash variations
    if parsed.path != "/":
        url = url.rstrip("/")

    return url


# ==============================
# ROBOTS.TXT CHECK
# ==============================

def load_robots_rules():
    robots = RobotFileParser()
    robots_url = urljoin(BASE_URL, "robots.txt")

    try:
        response = requests.get(
            robots_url,
            headers=HEADERS,
            timeout=15
        )

        print("Robots URL:", robots_url)
        print("Robots Status:", response.status_code)

        if response.status_code == 200:
            robots.set_url(robots_url)
            robots.parse(response.text.splitlines())
            return robots

        if response.status_code == 404:
            robots.parse([
                "User-agent: *",
                "Allow: /"
            ])
            return robots

        print("Robots rules unavailable.")
        return None

    except requests.RequestException as error:
        print("Robots request failed:", error)
        return None


# ==============================
# CONTENT EXTRACTION
# ==============================

def extract_page_content(soup):

    title = (
        soup.title.get_text(" ", strip=True)
        if soup.title else ""
    )

    # Remove unnecessary elements
    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "iframe",
        "svg"
    ]):
        element.decompose()

    main_content = (
        soup.find("main")
        or soup.find("article")
        or soup.find("body")
    )

    if main_content:
        content = main_content.get_text(
            separator="\n",
            strip=True
        )
    else:
        content = soup.get_text(
            separator="\n",
            strip=True
        )

    # Remove excessive blank lines
    content = "\n".join(
        line.strip()
        for line in content.splitlines()
        if line.strip()
    )

    return title, content


# ==============================
# LINK DISCOVERY
# ==============================

def discover_links(soup, current_url, visited, queue):

    for link in soup.find_all("a", href=True):

        href = link["href"].strip()

        if not href:
            continue

        next_url = urljoin(current_url, href)
        next_url = normalize_url(next_url)

        if not is_allowed_url(next_url):
            continue

        parsed = urlparse(next_url)

        # Skip non-page resources and unwanted routes
        if parsed.query:
            continue

        path = parsed.path.lower()

        if path.endswith((
            ".jpg", ".jpeg", ".png", ".gif",
            ".webp", ".svg", ".mp4", ".mp3",
            ".zip", ".doc", ".docx", ".xls",
            ".xlsx", ".ppt", ".pptx"
        )):
            continue

        if any(
            word in path
            for word in (
                "/login",
                "/register",
                "/logout",
                "/apply-now"
            )
        ):
            continue

        if next_url not in visited and next_url not in queue:
            queue.append(next_url)


# ==============================
# MAIN WEBSITE CRAWLER
# ==============================

def crawl_website():

    print("\n================================")
    print("GRD WEBSITE CRAWLER STARTED")
    print("================================\n")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Test homepage access
    print("Testing homepage connection...")

    session = requests.Session()
    session.headers.update(HEADERS)

    try:
        test_response = session.get(
            BASE_URL,
            timeout=REQUEST_TIMEOUT
        )

        print("Homepage Status:", test_response.status_code)
        print("Final URL:", test_response.url)
        print(
            "Content Type:",
            test_response.headers.get("Content-Type")
        )

        test_response.raise_for_status()

    except requests.RequestException as error:
        print("Homepage connection failed:", error)
        return []

    # Check robots.txt
    robots = load_robots_rules()

    if robots is None:
        print("Crawler stopped: robots.txt could not be checked.")
        return []

    # Initialize crawler
    queue = deque([normalize_url(BASE_URL)])
    visited = set()
    records = []

    while queue and len(visited) < MAX_PAGES:

        url = queue.popleft()

        if url in visited:
            continue

        if not is_allowed_url(url):
            continue

        if not robots.can_fetch(HEADERS["User-Agent"], url):
            print("Blocked by robots.txt:", url)
            continue

        try:
            print("\nFetching:", url)

            response = session.get(
                url,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type:
                print("Skipping non-HTML page:", url)
                continue

            visited.add(url)

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            title, content = extract_page_content(soup)

            if content and len(content.strip()) > 30:

                record = {
                    "title": title or "Untitled Page",
                    "url": url,
                    "content": content,
                    "source_type": "website",
                    "retrieved_at": datetime.now(
                        timezone.utc
                    ).isoformat()
                }

                records.append(record)

                print("Collected:", title or url)

            else:
                print("No useful text found:", url)

            # Discover additional pages
            discover_links(
                soup,
                url,
                visited,
                queue
            )

            print("Pages collected:", len(records))
            print("URLs remaining:", len(queue))

            time.sleep(REQUEST_DELAY)

        except requests.RequestException as error:
            print("Request failed:", url, "|", error)

        except Exception as error:
            print("Unexpected error:", url, "|", error)

    # Save records to JSONL
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for record in records:
            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    print("\n================================")
    print("CRAWLING COMPLETED")
    print("================================")

    print("Pages visited:", len(visited))
    print("Pages collected:", len(records))
    print("Saved at:", OUTPUT_FILE)

    return records
