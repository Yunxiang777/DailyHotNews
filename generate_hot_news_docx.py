"""Create a Word digest of the five hottest Economic Daily News stories."""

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

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from lxml import html


HOT_NEWS_URL = "https://money.udn.com/rank/pv/1001/5590"
USER_AGENT = "DailyHotNews/1.0 (personal news digest)"
SUMMARY_LIMIT = 48


@dataclass(frozen=True)
class Story:
    rank: int
    title: str
    url: str
    published: str
    teaser: str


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


def add_hyperlink(paragraph, text: str, url: str) -> None:
    relationship_id = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    text_element = OxmlElement("w:t")
    text_element.text = text
    run.append(text_element)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def set_east_asia_font(style, font_name: str) -> None:
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def build_document(stories: list[Story], output_path: Path) -> None:
    document = Document()
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    for style_name in ("Normal", "Title", "Heading 1", "Heading 2"):
        set_east_asia_font(document.styles[style_name], "Microsoft JhengHei")
    normal = document.styles["Normal"]
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.1
    normal.paragraph_format.space_after = Pt(6)
    title_style = document.styles["Title"]
    title_style.font.size = Pt(18)
    title_style.font.bold = True
    title_style.font.color.rgb = RGBColor(28, 55, 82)
    for border in title_style.element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    heading = document.styles["Heading 1"]
    heading.font.size = Pt(14)
    heading.font.bold = True
    heading.font.color.rgb = RGBColor(28, 55, 82)
    heading.paragraph_format.keep_with_next = True

    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("經濟日報每日熱門新聞前五則")

    captured_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    metadata = document.add_paragraph()
    metadata.alignment = WD_ALIGN_PARAGRAPH.CENTER
    metadata.add_run(f"擷取時間：{captured_at}  |  排名來源：經濟日報「最熱」清單")

    intro = document.add_paragraph(
        "以下依經濟日報「最熱」清單順序列出前五則。每則附發布時間、短導讀與原文連結；"
        "導讀取自新聞列表摘要並限制篇幅，完整內容請開啟原文。"
    )
    intro.paragraph_format.space_after = Pt(12)

    for story in stories:
        heading_paragraph = document.add_paragraph(style="Heading 1")
        heading_paragraph.add_run(f"{story.rank}. {story.title}")

        date_paragraph = document.add_paragraph()
        date_paragraph.add_run("發布時間：").bold = True
        date_paragraph.add_run(story.published)

        summary = story.teaser
        if len(summary) > SUMMARY_LIMIT:
            summary = summary[:SUMMARY_LIMIT].rstrip("，。；：、 ") + "……"
        if not summary:
            summary = "經濟日報熱門新聞，請開啟原文查看報導內容。"
        summary_paragraph = document.add_paragraph()
        summary_paragraph.add_run("短導讀：").bold = True
        summary_paragraph.add_run(summary)

        source_paragraph = document.add_paragraph()
        add_hyperlink(source_paragraph, "閱讀經濟日報原文", story.url)
        source_paragraph.paragraph_format.space_after = Pt(12)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("來源：經濟日報。此文件為新聞導讀，不構成投資建議。")
    footer.runs[0].font.size = Pt(9)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch the five hottest Economic Daily News stories and create a Word digest."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output .docx path (default: output/HotNews_YYYY-MM-DD.docx).",
    )
    args = parser.parse_args()

    now = datetime.now().astimezone()
    output_path = args.output or Path("output") / f"HotNews_{now:%Y-%m-%d}.docx"
    try:
        stories = get_top_stories(5)
        build_document(stories, output_path)
    except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as exc:
        print(f"Could not create the hot-news document: {exc}", file=sys.stderr)
        return 1

    print(f"Created {output_path.resolve()} with {len(stories)} stories.")
    for story in stories:
        print(f"{story.rank}. {story.title} — {story.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
