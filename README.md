# StatusWatcher

StatusWatcher is a lightweight Python service that monitors public status pages
(OpenAI, GitHub, AWS, Cloudflare, etc.) using Atom/RSS feeds and logs new incidents
in real time.

It uses event-driven polling with HTTP caching and deduplication to efficiently
detect new updates without scraping.

---

## High-Level Architecture

```
Status Feeds (Atom/RSS)
        ↓
Feed Fetcher (feedparser + HTTP cache)
        ↓
Deduplication (Entry ID tracking)
        ↓
HTML Normalization (BeautifulSoup)
        ↓
Event Processor
        ↓
Console Logger
```

* Feeds are fetched periodically using conditional requests
* Only new entries are processed
* HTML summaries are cleaned before logging
* Designed to scale to multiple providers

---

## Features

* Async feed monitoring
* Deduplication using entry IDs
* HTML sanitization
* ISO timestamp parsing
* Supports multiple providers
* Local test feed support

---

## Requirements

* Python 3.10+
* feedparser
* beautifulsoup4

Install dependencies:

```bash
pip install feedparser beautifulsoup4
```

---

## Run Locally

Start the monitor:

```bash
python monitor.py
```

The service runs continuously and prints new incidents to the console.

---

## Testing with Local Feed

You can simulate incidents using a local Atom feed.

### 1. Create Test Feed

Create `test-feed.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Test Status Feed</title>

  <entry>
    <id>incident-001</id>
    <title>API - Degraded Performance</title>
    <updated>2026-02-25T15:00:00Z</updated>
    <summary>
      &lt;b&gt;Status:&lt;/b&gt; Degraded due to high load
    </summary>
  </entry>
</feed>
```

---

### 2. Start Local Server

From the project directory:

```bash
python -m http.server 8000
```

---

### 3. Enable Local Feed

In `monitor.py`:

```python
FEEDS = {
    "LocalTest": "http://localhost:8000/test-feed.xml"
}
```

---

### 4. Trigger New Events

To simulate a new incident:

* Edit `test-feed.xml`
* Change the `<id>` value (e.g., `incident-002`)
* Save the file

The monitor will detect it in the next cycle.

---

## Example Output

```
============================================================
[2026-02-25 06:04:28]
Product: API - Degraded Performance
Status: Degraded due to high load
============================================================
```

---

## Deployment

The service can be deployed as a background worker using:

* Docker
* Fly.io
* systemd
* Railway / Render

It is designed to run as a long-lived monitoring process.

---

## License

MIT
