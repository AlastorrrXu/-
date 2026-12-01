"""从分段中文随笔生成可离线阅读、可直接发布到 GitHub Pages 的网页。"""

from collections import defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
from string import Template


SOURCE = Path(__file__).resolve().parent
OUTPUT = SOURCE.parent
FEATURED_PATH = "renlei-tujian/01"
FEATURED_QUOTE = "记忆中的一切都是那样的压抑和泥泞，仿佛连日子也是晾不干的。"
PAGE_MARKER = "<!-- Built from manuscripts by build.py -->"


@dataclass
class Essay:
    series: str
    title: str
    paragraphs: list[str]
    slug: str
    number: int

    @property
    def path(self):
        return f"{self.slug}/{self.number:02d}/index.html"


def read_essay(path):
    blocks = re.split(r"\n[ \t]*\n+", path.read_text(encoding="utf-8-sig").strip())
    if len(blocks) < 3 or not blocks[0].startswith("# ") or not blocks[1].startswith("## "):
        raise ValueError(f"{path.name} 开头需要系列名（#）、篇名（##）和至少一段正文，以空行分隔。")
    slug = path.parent.name
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"请用小写英文字母、数字和连字符为系列文件夹命名：{slug}")
    if not re.fullmatch(r"[0-9]+", path.stem) or int(path.stem) == 0:
        raise ValueError(f"请用正整数为稿件编号：{path.name}")
    return Essay(blocks[0][2:].strip(), blocks[1][3:].strip(), blocks[2:], slug, int(path.stem))


def read_template(name):
    return Template((SOURCE / "templates" / name).read_text(encoding="utf-8"))


def index_entries(groups):
    sections = []
    for essays in groups.values():
        if len(groups) > 1:
            sections.append(f'      <h3 class="group-heading">{escape(essays[0].series)}</h3>')
        sections.append('      <ul class="collection-list">')
        for essay in essays:
            sections.append(
                f'        <li class="entry"><a href="{essay.path}">'
                f'<span class="entry-title">{escape(essay.title)}</span>'
                '<span class="entry-action" aria-hidden="true">阅读全文</span></a></li>'
            )
        sections.append("      </ul>")
    return "\n".join(sections)


def build():
    essays = sorted(
        (read_essay(path) for path in (SOURCE / "manuscripts").glob("*/*.md")),
        key=lambda essay: (essay.slug, essay.number),
    )
    paths = {essay.path for essay in essays}
    if len(paths) != len(essays):
        raise ValueError("同一系列中有重复的篇号。")
    if not essays:
        raise ValueError("请先在 manuscripts 中加入一篇随笔。")
    groups = defaultdict(list)
    for essay in essays:
        groups[essay.slug].append(essay)
    for group in groups.values():
        if any(essay.series != group[0].series for essay in group):
            raise ValueError(f"{group[0].slug} 中的系列名不一致。")

    featured = next((essay for essay in essays if essay.path == f"{FEATURED_PATH}/index.html"), essays[0])
    excerpt = FEATURED_QUOTE if any(FEATURED_QUOTE in p for p in featured.paragraphs) else featured.paragraphs[0].split("。")[0] + "。"
    page = read_template("page.html")
    story = read_template("article.html")
    home = read_template("index.html").substitute(
        series=escape(featured.series), excerpt=escape(excerpt), first_url=featured.path,
        count=len(essays), entries=index_entries(groups),
    )
    pages = {"index.html": page.substitute(
        title="汉语随笔", description=escape(f"中文随笔集。{featured.series}。{excerpt}"),
        root="", archive_url="#mulu", content=home,
    )}
    for group in groups.values():
        for position, essay in enumerate(group):
            neighbors = []
            if position:
                previous = group[position - 1]
                neighbors.append(f'        <a rel="prev" href="../../{previous.path}">上一篇 · {escape(previous.title)}</a>')
            if position + 1 < len(group):
                following = group[position + 1]
                neighbors.append(f'        <a rel="next" href="../../{following.path}">下一篇 · {escape(following.title)}</a>')
            paragraphs = "\n".join(f"        <p>{escape(p)}</p>" for p in essay.paragraphs)
            content = story.substitute(
                series=escape(essay.series), heading=escape(essay.title),
                paragraphs=paragraphs, neighbors="\n".join(neighbors),
            )
            pages[essay.path] = page.substitute(
                title=escape(f"{essay.title}｜{essay.series} · 汉语随笔"),
                description=escape(essay.paragraphs[0].partition("。")[0] + "。"),
                root="../../", archive_url="../../index.html#mulu", content=content,
            )
    for route, html in pages.items():
        target = OUTPUT / route
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html.replace("<!doctype html>", f"<!doctype html>\n{PAGE_MARKER}", 1), encoding="utf-8")
    for old in OUTPUT.glob("*/*/index.html"):
        if old.relative_to(OUTPUT).as_posix() not in pages and PAGE_MARKER in old.read_text(encoding="utf-8")[:140]:
            old.unlink()
    print(f"已生成目录和 {len(essays)} 篇随笔。")


if __name__ == "__main__":
    build()
