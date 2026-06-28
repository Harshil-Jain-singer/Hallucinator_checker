from tavily import TavilyClient
from dotenv import load_dotenv
import os
import re

load_dotenv()
client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def clean_text(text: str) -> str:
    """Remove noise from raw Tavily scraped content."""

    # Remove markdown headers (## Heading, ### Heading)
    text = re.sub(r'#{1,6}\s+.*', '', text)

    # Remove lines that look like entity IDs or tracking codes
    # e.g. "703634 lodz e1542320571447"
    text = re.sub(r'\b\d{5,}\s+\w+\s+e\d{10,}\b', '', text)

    # Remove lines with non-Latin scripts (Hebrew, Arabic, etc.)
    text = re.sub(r'[^\x00-\x7F\u00C0-\u024F]+', '', text)

    # Remove short noisy lines (nav links, "Ask Here", "See All", lone numbers)
    lines = text.split('\n')
    clean_lines = []
    for line in lines:
        line = line.strip()
        # Keep only lines with enough real content (at least 40 chars and a space)
        if len(line) >= 40 and ' ' in line:
            clean_lines.append(line)

    return '\n\n'.join(clean_lines)


def search_evidence(queries: list[str]) -> str:
    """Run multiple Tavily queries, deduplicate by URL, clean and return merged evidence."""

    seen_urls = set()
    all_content = []

    for query in queries:
        try:
            response = client.search(
                query=query,
                search_depth="advanced",
                max_results=3
            )
            for result in response.get("results", []):
                url = result.get("url", "")
                content = result.get("content", "").strip()
                if url not in seen_urls and content:
                    seen_urls.add(url)
                    cleaned = clean_text(content)
                    if cleaned:  # Only add if something survived cleaning
                        all_content.append(cleaned)
        except Exception:
            continue

    return '\n\n'.join(all_content)