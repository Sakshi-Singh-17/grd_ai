
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag, unquote
from urllib.robotparser import RobotFileParser
from datetime import datetime, timezone
from io import BytesIO
import hashlib
import json
import re

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader


# =====================================
# CONFIGURATION
# =====================================

BASE_URL = "https://grdedu.in/"

ALLOWED_DOMAINS = {
    "grdedu.in",
    "www.grdedu.in"
}

BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENTS_DIR = BASE_DIR / "documents"
KNOWLEDGE_DIR = BASE_DIR / "knowledge"

WEBSITE_FILE = KNOWLEDGE_DIR / "website_content.jsonl"
OUTPUT_FILE = KNOWLEDGE_DIR / "pdf_content.jsonl"

MAX_PDFS = 100
MAX_PDF_SIZE = 30 * 1024 * 1024
REQUEST_TIMEOUT = 30

HEADERS = {
    "User-Agent": "GRDAdmissionAssistant/1.0"
}

SEED_URLS = [
    "https://grdedu.in/",
    "https://grdedu.in/admission",
    "https://grdedu.in/downloads",
    "https://grdedu.in/programs",
    "https://grdedu.in/schools",
    "https://grdedu.in/sitemap"
]


# =====================================
# URL VALIDATION
# =====================================

def is_allowed_url(url):

    parsed = urlparse(url)

    return (
        parsed.scheme in ("http", "https")
        and parsed.netloc.lower() in ALLOWED_DOMAINS
    )


def normalize_url(url):

    return urldefrag(url).url


def is_pdf_url(url):

    path = urlparse(url).path.lower()
    return path.endswith(".pdf")


# =====================================
# ROBOTS.TXT
# =====================================

def load_robots_rules():

    robots_url = urljoin(BASE_URL, "robots.txt")
    robots = RobotFileParser()

    try:

        response = requests.get(
            robots_url,
            headers=HEADERS,
            timeout=15
        )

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

        print("Unable to verify robots.txt.")
        return None

    except requests.RequestException as error:

        print("Robots error:", error)
        return None


# =====================================
# WEBSITE PAGE URLS
# =====================================

def get_website_urls():

    urls = set(SEED_URLS)

    if not WEBSITE_FILE.exists():

        print("Website content file not found.")
        print("Using seed URLs only.")

        return sorted(urls)

    try:

        with open(
            WEBSITE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                try:

                    record = json.loads(line)
                    url = record.get("url", "")

                    if is_allowed_url(url):
                        urls.add(normalize_url(url))

                except json.JSONDecodeError:
                    continue

    except OSError as error:

        print("Could not read website file:", error)

    return sorted(urls)


# =====================================
# DISCOVER PDF LINKS
# =====================================

def discover_pdf_links(session, robots):

    website_urls = get_website_urls()

    pdf_links = set()

    print("\nDiscovering PDF links...")
    print("Website pages to inspect:", len(website_urls))

    for page_url in website_urls:

        if not is_allowed_url(page_url):
            continue

        if not robots.can_fetch(
            HEADERS["User-Agent"],
            page_url
        ):
            print("Blocked by robots.txt:", page_url)
            continue

        try:

            response = session.get(
                page_url,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type:
                continue

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            for link in soup.find_all("a", href=True):

                pdf_url = normalize_url(
                    urljoin(page_url, link["href"].strip())
                )

                if not is_allowed_url(pdf_url):
                    continue

                if not robots.can_fetch(
                    HEADERS["User-Agent"],
                    pdf_url
                ):
                    continue

                if is_pdf_url(pdf_url):

                    pdf_links.add(pdf_url)

                    print("Found PDF:", pdf_url)

        except requests.RequestException as error:

            print("Page scan failed:", page_url, error)

    print("\nTotal PDF links found:", len(pdf_links))

    return sorted(pdf_links)


# =====================================
# SAFE FILE NAME
# =====================================

def make_filename(url):

    path_name = Path(
        unquote(urlparse(url).path)
    ).name

    filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        path_name
    )

    if not filename.lower().endswith(".pdf"):
        filename += ".pdf"

    url_hash = hashlib.sha256(
        url.encode("utf-8")
    ).hexdigest()[:10]

    return f"{Path(filename).stem}_{url_hash}.pdf"


# =====================================
# DOWNLOAD PDF FILES
# =====================================

def download_pdfs(pdf_links, session):

    DOCUMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    downloaded = []

    for index, url in enumerate(pdf_links[:MAX_PDFS], start=1):

        print(f"\nDownloading PDF {index}/{min(len(pdf_links), MAX_PDFS)}")
        print(url)

        try:

            with session.get(
                url,
                timeout=REQUEST_TIMEOUT,
                stream=True
            ) as response:

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if (
                    "application/pdf" not in content_type
                    and not is_pdf_url(url)
                ):
                    print("Skipped: Not a PDF.")
                    continue

                content_length = response.headers.get(
                    "Content-Length"
                )

                if content_length and int(content_length) > MAX_PDF_SIZE:
                    print("Skipped: PDF is too large.")
                    continue

                filename = make_filename(url)
                file_path = DOCUMENTS_DIR / filename

                total_size = 0

                with open(file_path, "wb") as file:

                    for chunk in response.iter_content(
                        chunk_size=8192
                    ):

                        if not chunk:
                            continue

                        total_size += len(chunk)

                        if total_size > MAX_PDF_SIZE:
                            raise ValueError(
                                "PDF exceeds maximum allowed size."
                            )

                        file.write(chunk)

                # Verify PDF file
                with open(file_path, "rb") as file:
                    if not file.read(5).startswith(b"%PDF-"):
                        file_path.unlink(missing_ok=True)
                        print("Skipped: Invalid PDF file.")
                        continue

                downloaded.append({
                    "filename": filename,
                    "url": url,
                    "path": str(file_path)
                })

                print("Downloaded:", filename)

        except (requests.RequestException, ValueError, OSError) as error:

            print("Download failed:", url, error)

    print("\nPDF downloads completed.")
    print("Downloaded files:", len(downloaded))

    return downloaded


# =====================================
# EXTRACT PDF TEXT
# =====================================

def extract_pdf_text(pdf_path, source_url):

    records = []

    try:

        reader = PdfReader(str(pdf_path))

        print("\nProcessing:", pdf_path.name)
        print("Total pages:", len(reader.pages))

        if reader.is_encrypted:

            try:
                reader.decrypt("")
            except Exception:
                print("Encrypted PDF skipped:", pdf_path.name)
                return records

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            try:

                content = page.extract_text() or ""

                if content.strip():

                    records.append({
                        "title": pdf_path.name,
                        "source": source_url,
                        "source_type": "pdf",
                        "page_number": page_number,
                        "content": content.strip(),
                        "retrieved_at": datetime.now(
                            timezone.utc
                        ).isoformat()
                    })

                    print("Extracted page:", page_number)

            except Exception as error:

                print(
                    "Page extraction failed:",
                    page_number,
                    error
                )

    except Exception as error:

        print("PDF processing failed:", pdf_path.name, error)

    return records


# =====================================
# PROCESS DOWNLOADED PDF FILES
# =====================================

def process_local_pdfs():

    DOCUMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    KNOWLEDGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    all_records = []

    pdf_files = list(
        DOCUMENTS_DIR.glob("*.pdf")
    )

    print("\nPDF files available:", len(pdf_files))

    # Load source URLs for downloaded files
    source_file = DOCUMENTS_DIR / "pdf_sources.json"

    source_mapping = {}

    if source_file.exists():

        with open(
            source_file,
            "r",
            encoding="utf-8"
        ) as file:

            source_mapping = json.load(file)

    for pdf_path in pdf_files:

        source_url = source_mapping.get(
            pdf_path.name,
            str(pdf_path)
        )

        records = extract_pdf_text(
            pdf_path,
            source_url
        )

        all_records.extend(records)

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for record in all_records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    print("\n================================")
    print("PDF EXTRACTION COMPLETED")
    print("================================")

    print("PDF files processed:", len(pdf_files))
    print("Pages extracted:", len(all_records))
    print("Saved at:", OUTPUT_FILE)

    return all_records


# =====================================
# COMPLETE PDF PIPELINE
# =====================================

def run_pdf_pipeline():

    print("\n================================")
    print("GRD PDF COLLECTION STARTED")
    print("================================")

    DOCUMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    KNOWLEDGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    robots = load_robots_rules()

    if robots is None:

        print("Stopped: Cannot verify website crawling permissions.")
        return []

    session = requests.Session()
    session.headers.update(HEADERS)

    pdf_links = discover_pdf_links(
        session,
        robots
    )

    downloaded = download_pdfs(
        pdf_links,
        session
    )

    # Save source URL mapping
    source_mapping = {
        item["filename"]: item["url"]
        for item in downloaded
    }

    source_file = DOCUMENTS_DIR / "pdf_sources.json"

    with open(
        source_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            source_mapping,
            file,
            ensure_ascii=False,
            indent=4
        )

    records = process_local_pdfs()

    print("\n================================")
    print("GRD PDF PIPELINE FINISHED")
    print("================================")

    return records
