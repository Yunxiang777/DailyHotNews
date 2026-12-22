"""Fetch five hot stories, accept a chat-generated summary, and email it."""

from __future__ import annotations

import os
import re
import smtplib
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from email.message import EmailMessage

from lxml import html
from dotenv import load_dotenv


load_dotenv()


HOT_NEWS_URL = "https://money.udn.com/rank/pv/1001/5590"
USER_AGENT = "DailyHotNews/1.0 (personal news digest)"
DEFAULT_EMAIL = "yunxiangwang777@gmail.com"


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


def send_summary_email(stories: list[Story], summary: str) -> None:
    sender = os.environ.get("GMAIL_ADDRESS", DEFAULT_EMAIL)
    recipient = os.environ.get("NEWS_EMAIL_TO", DEFAULT_EMAIL)
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    if not app_password:
        raise RuntimeError(
            "GMAIL_APP_PASSWORD is not set. Set your Google app password in this environment first."
        )

    captured_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    story_lines = "\n".join(f"{item.rank}. {item.title}" for item in stories)
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = f"經濟日報熱門新聞重點整理｜{captured_at}"
    message.set_content(
        f"經濟日報熱門新聞前五則（擷取時間：{captured_at}）\n\n"
        f"AI 重點整理：\n{summary.strip()}\n\n"
        f"本次排行：\n{story_lines}\n\n"
        "資料來源：經濟日報。內容為新聞摘要，不構成投資建議。"
    )
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=30) as smtp:
        smtp.login(sender, app_password.replace(" ", ""))
        smtp.send_message(message)


def main() -> int:
    if not os.environ.get("GMAIL_APP_PASSWORD"):
        print(
            "GMAIL_APP_PASSWORD is not set. Add your Google app password to the environment first.",
            file=sys.stderr,
        )
        return 1
    try:
        stories = get_top_stories(5)
        print("已抓到經濟日報熱門前五則，正在讀取文章內容……")
        stories = [get_article_text(story) for story in stories]
        for story in stories:
            preview = story.article_text[:500]
            print(f"\n第{story.rank}則｜{story.title}\n發布時間：{story.published}\n{preview}")
        print(
            "\n請把上面五則內容交給聊天室中的 AI 彙整，再將 AI 回覆的摘要貼到這個視窗。"
        )
        print("摘要貼完後，按 Ctrl+Z 再按 Enter，程式就會寄出郵件。")
        summary = sys.stdin.read().strip()
        if not summary:
            raise RuntimeError("No summary was entered; no email was sent.")
        send_summary_email(stories, summary)
    except (urllib.error.URLError, TimeoutError, OSError, RuntimeError, smtplib.SMTPException) as exc:
        print(f"執行失敗，郵件未寄出：{exc}", file=sys.stderr)
        return 1

    print(f"已將五則熱門新聞摘要寄到 {os.environ.get('NEWS_EMAIL_TO', DEFAULT_EMAIL)}。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

