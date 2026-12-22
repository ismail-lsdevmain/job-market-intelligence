"""Normalize the fields needed for role and skill analysis."""

from datetime import UTC, datetime
from html.parser import HTMLParser


class _Description(HTMLParser):
    # Keep inline formatting inside words, but separate paragraphs and list items.
    boundaries = {"br", "div", "p", "li", "td", "th", "section", "hr",
                  "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = True
        if tag in self.boundaries:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = False
        if tag in self.boundaries:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def clean_listing(job: dict) -> dict:
    def text(field):
        value = job.get(field)
        if value is None:
            return ""
        if not isinstance(value, str):
            raise ValueError(f"{job['guid']}: expected text in {field}")
        return " ".join(value.split())

    title = text("title")
    if not title:
        raise ValueError(f"{job['guid']}: missing title")

    description = _Description()
    description.feed(text("description"))
    description.close()

    published = None
    timestamp = job.get("pubDate")
    if timestamp is not None:
        if type(timestamp) is not int:
            raise ValueError(f"{job['guid']}: expected Unix seconds in pubDate")
        try:
            published = datetime.fromtimestamp(timestamp, UTC).date().isoformat()
        except (OverflowError, OSError, ValueError) as error:
            raise ValueError(f"{job['guid']}: invalid pubDate") from error

    return {
        "guid": job["guid"],
        "title": title,
        "company": text("companyName") or None,
        "company_slug": text("companySlug") or None,
        "description": " ".join("".join(description.parts).split()),
        "published": published,
    }
