import asyncio
import feedparser
import logging
from datetime import datetime, timezone
from typing import Dict
from bs4 import BeautifulSoup

# ---------------- CONFIG ---------------- #

FEEDS = {
    "OpenAI": "https://status.openai.com/history.atom",
    "LocalTest": "http://localhost:8000/test-feed.xml",
}

CHECK_INTERVAL = 60  # seconds

# ---------------------------------------- #


class FeedState:
    """
    Keeps track of last processed entry per feed.
    """

    def __init__(self):
        self.last_seen: Dict[str, str] = {}

    def is_new(self, feed_name: str, entry_id: str) -> bool:
        last_id = self.last_seen.get(feed_name)

        if last_id is None:
            return True

        return entry_id != last_id

    def update(self, feed_name: str, entry_id: str):
        self.last_seen[feed_name] = entry_id


class StatusMonitor:
    def __init__(self, feeds: Dict[str, str], interval: int):
        self.feeds = feeds
        self.interval = interval
        self.state = FeedState()

    async def start(self):
        logging.info("Starting status monitor...")

        while True:
            tasks = [
                self.check_feed(name, url)
                for name, url in self.feeds.items()
            ]

            await asyncio.gather(*tasks)

            await asyncio.sleep(self.interval)

    async def check_feed(self, name: str, url: str):
        """
        Fetch and process a single feed.
        """
        logging.debug(f"Checking feed: {name}")

        feed = feedparser.parse(url)

        if feed.bozo:
            logging.warning(f"Failed to parse feed: {name}")
            return

        if not feed.entries:
            return

        # Newest entry first
        latest = feed.entries[0]

        entry_id = latest.get("id") or latest.get("link")

        if not entry_id:
            return

        if not self.state.is_new(name, entry_id):
            return

        self.state.update(name, entry_id)

        self.process_entry(latest)

    def clean_html(self, raw_html: str) -> str:
        """
        Convert HTML summary into readable text.
        """
        soup = BeautifulSoup(raw_html, "html.parser")

        # Remove scripts/styles if any
        for tag in soup(["script", "style"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        # Remove extra spaces
        return " ".join(text.split())

    def process_entry(self, entry: dict):
        """
        Extract useful info and print.
        """
        product = entry.get("title", "No title")
        raw_summary = entry.get("summary", "No details")
        summary = self.clean_html(raw_summary)

        published = entry.get("updated")

        if published:
            ts = datetime.fromisoformat(published.replace("Z", "+00:00"))
        else:
            ts = datetime.now(timezone.utc)

        timestamp = ts.strftime("%Y-%m-%d %H:%M:%S")

        self.log_event(timestamp, product, summary)

    def log_event(
        self,
        timestamp: str,
        product: str,
        message: str,
    ):
        print("=" * 60)
        print(f"[{timestamp}]")
        print(f"Product: {product}")
        print(f"Status: {message.strip()}")
        print("=" * 60)
        print()


# ---------------- MAIN ---------------- #


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


async def main():
    setup_logging()

    monitor = StatusMonitor(
        feeds=FEEDS,
        interval=CHECK_INTERVAL,
    )

    await monitor.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")