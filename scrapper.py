
import requests
import json
import re
import time
import base64
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs

from bs4 import BeautifulSoup
import networkx as nx


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_URL = "https://www.tn.gov.in"

LISTING_URL = (
    "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="
)

PROJECT_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = PROJECT_DIR / "data" / "schemes"

ALL_SCHEMES_FILE = OUTPUT_DIR / "all_schemes.json"

REPORT_FILE = OUTPUT_DIR / "extraction_report.json"

GRAPH_FILE = OUTPUT_DIR / "agriculture_knowledge_graph.graphml"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    )
}

session = requests.Session()
session.headers.update(HEADERS)


# ============================================================
# 2. COMMON HELPER FUNCTIONS
# ============================================================

def clean_text(value):
    """Remove unnecessary spaces and newlines."""

    if not value:
        return ""

    return re.sub(r"\s+", " ", value).strip()


def get_page(url):
    """Download a webpage."""

    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()
        return response.text

    except requests.RequestException as error:
        print(f"Error downloading {url}: {error}")
        return None


def get_scheme_id_from_url(url):
    """Extract the original scheme ID from the URL."""

    query_parameters = parse_qs(urlparse(url).query)

    return query_parameters.get("id", [""])[0]


def normalize_scheme_id(raw_id):
    """
    Decode Base64 scheme IDs where possible.

    Returns:
        normalized_id: Decoded numeric ID, if available.
        original_id: Original ID from the source.
    """

    original_id = str(raw_id).strip()

    # Already a numeric ID
    if original_id.isdigit():
        return original_id, original_id

    try:
        decoded_id = (
            base64.b64decode(
                original_id,
                validate=True
            )
            .decode("utf-8")
            .strip()
        )

        if decoded_id.isdigit():
            return decoded_id, original_id

    except Exception:
        pass

    # Retain original value if decoding is unsuccessful
    return original_id, original_id


# ============================================================
# 3. DISCOVER SCHEME LINKS
# ============================================================

def discover_scheme_links():

    print("\nFetching scheme listing page...")

    html = get_page(LISTING_URL)

    if not html:
        return []

    soup = BeautifulSoup(html, "lxml")

    scheme_links = []

    # The scheme listing is contained in the content section
    content_section = soup.find(id="content")

    if not content_section:
        content_section = soup

    for anchor in content_section.find_all("a", href=True):

        href = anchor["href"].strip()

        if "scheme_details.php" not in href:
            continue

        scheme_name = clean_text(anchor.get_text())

        if not scheme_name:
            continue

        detail_url = urljoin(BASE_URL + "/", href)

        scheme_id = get_scheme_id_from_url(detail_url)

        if not scheme_id:
            continue

        scheme_links.append({
            "scheme_name": scheme_name,
            "scheme_id": scheme_id,
            "source_url": detail_url
        })

    # Remove duplicate URLs
    unique_links = {
        item["source_url"]: item
        for item in scheme_links
    }

    scheme_links = list(unique_links.values())

    print(f"Total schemes discovered: {len(scheme_links)}")

    return scheme_links


# ============================================================
# 4. EXTRACT SCHEME DETAILS
# ============================================================

def extract_scheme_details(scheme):

    url = scheme["source_url"]

    html = get_page(url)

    if not html:
        return None

    soup = BeautifulSoup(html, "lxml")

    details = {
        "scheme_id": scheme["scheme_id"],
        "scheme_name": scheme["scheme_name"],
        "department": "",
        "sponsored_by": "",
        "beneficiaries": "",
        "benefit_types": "",
        "description": "",
        "source_url": url
    }

    # Extract table rows containing labels and values
    for row in soup.find_all("tr"):

        cells = row.find_all(["td", "th"])

        if len(cells) < 2:
            continue

        label = clean_text(cells[0].get_text()).lower()

        value = clean_text(
            " ".join(cell.get_text(" ", strip=True)
                     for cell in cells[1:])
        )

        if not value:
            continue

        if "department" in label:
            details["department"] = value

        elif "sponsered by" in label or "sponsored by" in label:
            details["sponsored_by"] = value

        elif "beneficiar" in label:
            details["beneficiaries"] = value

        elif "benefit" in label:
            details["benefit_types"] = value

        elif "description" in label or "about the scheme" in label:
            details["description"] = value

    return details


# ============================================================
# 5. SCRAPE ALL SCHEMES
# ============================================================

def scrape_all_schemes():

    scheme_links = discover_scheme_links()

    all_schemes = []
    failed_schemes = []

    print("\nStarting scheme detail extraction...")

    for index, scheme in enumerate(scheme_links, start=1):

        print(
            f"[{index}/{len(scheme_links)}] "
            f"Extracting: {scheme['scheme_name']}"
        )

        details = extract_scheme_details(scheme)

        if details:

            all_schemes.append(details)

            # Save individual scheme JSON
            filename = re.sub(
                r"[^a-zA-Z0-9_-]+",
                "_",
                scheme["scheme_name"]
            ).strip("_")

            output_file = OUTPUT_DIR / f"{filename}.json"

            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(
                    details,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

        else:

            failed_schemes.append({
                "scheme_name": scheme["scheme_name"],
                "source_url": scheme["source_url"]
            })

        # Avoid sending requests too quickly
        time.sleep(0.5)

    # Save all schemes in one JSON file
    with open(ALL_SCHEMES_FILE, "w", encoding="utf-8") as file:

        json.dump(
            all_schemes,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Create extraction report
    report = {
        "total_discovered": len(scheme_links),
        "total_successful": len(all_schemes),
        "total_failed": len(failed_schemes),
        "failed_schemes": failed_schemes
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nExtraction completed.")
    print(json.dumps(report, indent=4))

    return all_schemes


# ============================================================
# 6. VALIDATE EXTRACTED DATA
# ============================================================

def validate_schemes(schemes):

    print("\nValidating extracted data...")

    required_fields = [
        "scheme_name",
        "department",
        "beneficiaries",
        "benefit_types",
        "source_url"
    ]

    validation_report = {}

    for field in required_fields:

        missing_count = sum(
            1 for scheme in schemes
            if not clean_text(scheme.get(field, ""))
        )

        validation_report[field] = {
            "missing": missing_count,
            "total": len(schemes)
        }

    print(json.dumps(validation_report, indent=4))

    return validation_report


# ============================================================
# 7. KNOWLEDGE GRAPH HELPER
# ============================================================

def split_values(value):
    """
    Convert comma-separated values into individual values.

    This is a basic extraction approach. It does not infer
    relationships that are not explicitly present in the data.
    """

    if not value:
        return []

    return [
        clean_text(item)
        for item in re.split(r"[,;\n]", str(value))
        if clean_text(item)
    ]


# ============================================================
# 8. BUILD KNOWLEDGE GRAPH
# ============================================================

def build_knowledge_graph(schemes):

    print("\nBuilding Knowledge Graph...")

    graph = nx.DiGraph()

    for scheme in schemes:

        # ----------------------------------------------------
        # Normalize scheme ID
        # ----------------------------------------------------

        raw_scheme_id = scheme.get("scheme_id", "")

        normalized_scheme_id, original_scheme_id = (
            normalize_scheme_id(raw_scheme_id)
        )

        scheme_node_id = f"SCHEME_{normalized_scheme_id}"

        # ----------------------------------------------------
        # Scheme node
        # ----------------------------------------------------

        graph.add_node(
            scheme_node_id,
            node_type="Scheme",
            scheme_id=normalized_scheme_id,
            original_scheme_id=original_scheme_id,
            name=scheme.get("scheme_name", ""),
            description=scheme.get("description", ""),
            source_url=scheme.get("source_url", "")
        )

        # ----------------------------------------------------
        # Department node and relationship
        # ----------------------------------------------------

        department = clean_text(
            scheme.get("department", "")
        )

        if department:

            department_node_id = f"DEPT_{department}"

            graph.add_node(
                department_node_id,
                node_type="Department",
                name=department
            )

            graph.add_edge(
                department_node_id,
                scheme_node_id,
                relationship="OFFERS"
            )

        # ----------------------------------------------------
        # Beneficiary nodes and relationships
        # ----------------------------------------------------

        beneficiaries = split_values(
            scheme.get("beneficiaries", "")
        )

        for beneficiary in beneficiaries:

            beneficiary_node_id = (
                f"BENEFICIARY_{beneficiary}"
            )

            graph.add_node(
                beneficiary_node_id,
                node_type="Beneficiary",
                name=beneficiary
            )

            graph.add_edge(
                scheme_node_id,
                beneficiary_node_id,
                relationship="TARGETS"
            )

        # ----------------------------------------------------
        # Benefit nodes and relationships
        # ----------------------------------------------------

        benefits = split_values(
            scheme.get("benefit_types", "")
        )

        for benefit in benefits:

            benefit_node_id = f"BENEFIT_{benefit}"

            graph.add_node(
                benefit_node_id,
                node_type="Benefit",
                name=benefit
            )

            graph.add_edge(
                scheme_node_id,
                benefit_node_id,
                relationship="PROVIDES"
            )

    # --------------------------------------------------------
    # Save GraphML
    # --------------------------------------------------------

    nx.write_graphml(graph, GRAPH_FILE)

    print("\nKnowledge Graph generated successfully.")

    print(f"Total nodes: {graph.number_of_nodes()}")
    print(f"Total edges: {graph.number_of_edges()}")

    print(f"Graph saved at: {GRAPH_FILE}")

    return graph


# ============================================================
# 9. MAIN EXECUTION
# ============================================================

def main():

    import sys

    if "--scrape" in sys.argv:

        print("\nMode: SCRAPE + GRAPH GENERATION")

        schemes = scrape_all_schemes()

    else:

        print("\nMode: EXISTING JSON + GRAPH GENERATION")

        if not ALL_SCHEMES_FILE.exists():

            print(
                "all_schemes.json not found. "
                "Run: python scraper.py --scrape"
            )

            return

        with open(
            ALL_SCHEMES_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            schemes = json.load(file)

    if not schemes:

        print("No scheme records available.")

        return

    validate_schemes(schemes)

    build_knowledge_graph(schemes)


if __name__ == "__main__":
    main()
