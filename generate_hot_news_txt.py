"""Fetch the five hottest Economic Daily News stories and save their text to TXT."""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from lxml import html


HOT_NEWS_URL = "https://money.udn.com/rank/pv/1001/5590"
USER_AGENT = "DailyHotNews/1.0 (personal news digest)"


@dataclass(frozen=True)
class Story:
    rank: int
    title: str
    url: str
    published: str
    teaser: str
    article_text: str = ""


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def fetch_html(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.5",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def get_top_stories(limit: int = 5) -> list[Story]:
    page = html.fromstring(fetch_html(HOT_NEWS_URL))
    anchors = page.xpath(
        "//section[contains(concat(' ', normalize-space(@class), ' '), ' listPage__hot ')]"
        "//li[contains(concat(' ', normalize-space(@class), ' '), ' story-headline-wrapper ')]"
        "//a[.//h3[contains(concat(' ', normalize-space(@class), ' '), ' story__headline ')]]"
    )

    stories: list[Story] = []
    seen_urls: set[str] = set()
    for anchor in anchors:
        href = urllib.parse.urljoin(HOT_NEWS_URL, anchor.get("href", ""))
        if not href or href in seen_urls:
            continue
        title_nodes = anchor.xpath(".//h3[contains(@class, 'story__headline')]")
        if not title_nodes:
            continue
        title = clean_text(" ".join(title_nodes[0].itertext()))
        teaser_nodes = anchor.xpath(".//p[contains(@class, 'story__text')]")
        teaser = clean_text(" ".join(teaser_nodes[0].itertext())) if teaser_nodes else ""
        item_text = clean_text(" ".join(anchor.xpath("ancestor::li[1]//text()")))
        timestamp = re.search(r"\b(20\d{2}-\d{2}-\d{2}\s+\d{2}:\d{2})\b", item_text)
        published = timestamp.group(1) if timestamp else "時間未提供"
        if title:
            seen_urls.add(href)
            stories.append(Story(len(stories) + 1, title, href, published, teaser))
        if len(stories) >= limit:
            break

    if len(stories) < limit:
        raise RuntimeError(
            f"Expected {limit} hot stories, but only found {len(stories)}. "
            "The Economic Daily News page layout may have changed."
        )
    return stories


def get_article_text(story: Story) -> Story:
    """Fetch a story page and collect its readable article paragraphs."""
    page = html.fromstring(fetch_html(story.url))
    candidates = page.xpath(
        "//article//p[not(ancestor::footer)] | "
        "//div[contains(@class, 'article-body')]//p | "
        "//div[contains(@class, 'story-body')]//p"
    )
    paragraphs: list[str] = []
    seen: set[str] = set()
    for node in candidates:
        value = clean_text(" ".join(node.itertext()))
        if len(value) < 20 or value in seen:
            continue
        if any(
            marker in value
            for marker in ("歡迎用「轉貼」", "延伸閱讀", "猜你喜歡", "$(document).ready", "...more")
        ):
            continue
        seen.add(value)
        paragraphs.append(value)
    body = " ".join(paragraphs)
    if len(body) < 80:
        body = story.teaser
    if not body:
        raise RuntimeError(f"Could not read article text for: {story.title}")
    return Story(story.rank, story.title, story.url, story.published, story.teaser, body[:12000])


def write_text(stories: list[Story], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    captured_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    sections = [f"經濟日報熱門新聞前五則（擷取時間：{captured_at}）"]
    for story in stories:
        sections.append(
            f"第{story.rank}則｜{story.title}\n發布時間：{story.published}\n"
            f"網址：{story.url}\n文章內容：{story.article_text}"
        )
    content = "\n\n".join(sections) + "\n"
    output_path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch the five hottest Economic Daily News stories and save their article text to TXT."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output .txt path (default: output/HotNews_Raw_YYYY-MM-DD.txt).",
    )
    args = parser.parse_args()

    now = datetime.now().astimezone()
    output_path = args.output or Path("output") / f"HotNews_Raw_{now:%Y-%m-%d}.txt"
    try:
        stories = get_top_stories(5)
        print("Fetched top-five ranking. Reading article pages...")
        stories = [get_article_text(story) for story in stories]
        for story in stories:
            print(f"{story.rank}. {story.title} ({len(story.article_text)} chars)")
        write_text(stories, output_path)
    except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as exc:
        print(f"Could not fetch the hot-news articles: {exc}", file=sys.stderr)
        return 1

    print(f"Created {output_path.resolve()} with {len(stories)} stories.")
    for story in stories:
        print(f"{story.rank}. {story.title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

