#!/usr/bin/env python3
"""Static bilingual pre-renderer and SEO/GEO generator for josedercysilva.github.io."""

from __future__ import annotations

import html
import json
import re
import subprocess
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://josedercysilva.github.io"
CSS_VER = "16"
JS_VER = "21"

AUTHOR_NAME = "José Dercy"
AUTHOR_FULL = "José Dercy Vieira da Silva Filho"
AUTHOR_ALT = ["José Dercy Silva", "José Dercy Vieira da Silva Filho", "josedercysilva"]
SAME_AS = [
    "https://github.com/josedercysilva",
    "https://www.linkedin.com/in/josedercysilva",
    "https://www.tabnews.com.br/josedercysilva",
    "https://dev.to/josedercysilva",
    "https://news.ycombinator.com/user?id=josedercysilva",
    "https://lattes.cnpq.br/9814091576022006",
]

KNOWS_ABOUT = [
    "C",
    "C++17",
    "Linux Kernel",
    "PREEMPT_RT",
    "POSIX Threads",
    "Verilog HDL",
    "FPGA",
    "MIPS Architecture",
    "Processing-in-Memory",
    "CXL 3.0",
    "PyTorch",
    "Go",
    "Web Development",
]


def _normalize_profile_url(url: str) -> str:
    return re.sub(r"^https?://(?:www\.)?", "", url.strip().rstrip("/").lower())


PROFILE_URLS = {_normalize_profile_url(u) for u in SAME_AS}

PT_MONTHS_LONG = [
    "", "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]
PT_MONTHS_SHORT = [
    "", "jan.", "fev.", "mar.", "abr.", "mai.", "jun.",
    "jul.", "ago.", "set.", "out.", "nov.", "dez.",
]
EN_MONTHS_LONG = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
EN_MONTHS_SHORT = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

UI_SKILLS = {
    "pt": {
        "label": "CORE SKILLS",
        "columns": [
            {"title": "LINGUAGENS", "items": ["Linguagem C", "Java", "JavaScript", "TypeScript", "Python", "SQL", "Bash / Shell"]},
            {"title": "SISTEMAS", "items": ["Kernel Linux", "POSIX Threads", "CENT / PIM", "Fedora (QEMU)", "Concorrência"]},
            {"title": "WEB & BACKEND", "items": ["APIs RESTful", "HTML5 & CSS3", "PostgreSQL", "Modelagem SQL", "Arquitetura Web"]},
            {"title": "FERRAMENTAS", "items": ["Git & GitHub", "Google Antigravity", "Zed Editor", "Manjaro Linux", "GCC & Make"]},
        ],
    },
}

MD = MarkdownIt("commonmark", {"html": True, "typographer": False}).enable("table").enable("strikethrough")
SPECIAL_URL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|/|#)", re.IGNORECASE)


def format_date(date_str: str, lang: str, style: str = "long") -> str:
    year, month, day = (int(x) for x in date_str.split("-"))
    if lang == "pt":
        if style == "short":
            return f"{day:02d} de {PT_MONTHS_SHORT[month]}"
        return f"{day} de {PT_MONTHS_LONG[month]} de {year}"
    if style == "short":
        return f"{EN_MONTHS_SHORT[month]} {day}"
    return f"{EN_MONTHS_LONG[month]} {day}, {year}"


def format_rfc822(date_str: str) -> str:
    year, month, day = (int(x) for x in date_str.split("-"))
    dt = datetime(year, month, day, 12, 0, 0, tzinfo=timezone.utc)
    return format_datetime(dt)


def format_iso_datetime(date_str: str, tz_offset: str = "-04:00") -> str:
    if "T" in date_str:
        return date_str
    return f"{date_str}T00:00:00{tz_offset}"


def strip_frontmatter(text: str) -> str:
    return re.sub(r"^---[\s\S]*?---\s*", "", text, count=1)


def slugify_video_id(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    return slug or "video"


def probe_video_metadata(video_path: Path) -> dict:
    meta: dict[str, int | str | None] = {"width": None, "height": None, "duration_iso": None}
    if not video_path.exists():
        return meta
    try:
        res = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,duration",
                "-of",
                "json",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode != 0:
            return meta
        data = json.loads(res.stdout or "{}")
        streams = data.get("streams") or []
        if not streams:
            return meta
        stream = streams[0]
        if stream.get("width"):
            meta["width"] = int(stream["width"])
        if stream.get("height"):
            meta["height"] = int(stream["height"])
        if stream.get("duration"):
            total_sec = max(1, round(float(stream["duration"])))
            mins, secs = divmod(total_sec, 60)
            meta["duration_iso"] = f"PT{mins}M{secs}S" if mins else f"PT{secs}S"
    except Exception:
        return meta
    return meta


def video_actions_html(video_id: str, lang: str) -> str:
    copy_label = "Copiar link do vídeo" if lang == "pt" else "Copy video link"
    focus_label = "Assistir em destaque" if lang == "pt" else "Watch in focus"
    esc_id = html.escape(video_id, quote=True)
    return (
        f'<div class="video-actions-bar">'
        f'<button type="button" class="video-action-btn" data-video-copy="{esc_id}">'
        f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f'<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path>'
        f'<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path>'
        f'</svg><span>{copy_label}</span>'
        f'</button>'
        f'<button type="button" class="video-action-btn" data-video-open="{esc_id}">'
        f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f'<polyline points="15 3 21 3 21 9"></polyline>'
        f'<polyline points="9 21 3 21 3 15"></polyline>'
        f'<line x1="21" y1="3" x2="14" y2="10"></line>'
        f'<line x1="3" y1="21" x2="10" y2="14"></line>'
        f'</svg><span>{focus_label}</span>'
        f'</button>'
        f'</div>'
    )


def resolve_rel(raw: str, source_dir: str, root_prefix: str) -> str:
    raw = raw.strip()
    if not raw or SPECIAL_URL_RE.match(raw):
        return raw
    cleaned = raw[2:] if raw.startswith("./") else raw
    if source_dir and not cleaned.startswith(source_dir + "/"):
        return f"{root_prefix}{source_dir}/{cleaned}"
    return f"{root_prefix}{cleaned}"


def render_markdown(
    md_path: Path,
    source_dir: str,
    root_prefix: str,
    lang: str = "pt",
    videos_out: list[dict] | None = None,
    default_poster_rel: str = "img/foto_josedercysilva.jpg",
) -> str:
    raw_md = strip_frontmatter(md_path.read_text(encoding="utf-8"))
    rendered = MD.render(raw_md)
    soup = BeautifulSoup(rendered, "html.parser")
    used_video_ids: set[str] = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or SPECIAL_URL_RE.match(href):
            if href.startswith(("http://", "https://")):
                a["target"] = "_blank"
                if _normalize_profile_url(href) in PROFILE_URLS:
                    a["rel"] = "me noopener noreferrer"
                else:
                    a["rel"] = "noopener noreferrer"
            continue
        a["href"] = resolve_rel(href, source_dir, root_prefix)
        a["target"] = "_blank"
        a["rel"] = "noopener noreferrer"

    for video in soup.find_all("video"):
        first_source = video.find("source", src=True)
        raw_src = (video.get("src") or (first_source["src"] if first_source else "")).strip()
        raw_poster = (video.get("poster") or "").strip()

        src_repo_rel = resolve_rel(raw_src, source_dir, "") if raw_src else ""
        poster_repo_rel = resolve_rel(raw_poster, source_dir, "") if raw_poster else default_poster_rel
        mime_type = (first_source.get("type") if first_source else None) or "video/mp4"

        base_id = slugify_video_id(video.get("data-video-id") or Path(src_repo_rel).stem)
        video_id = base_id
        suffix = 2
        while video_id in used_video_ids:
            video_id = f"{base_id}-{suffix}"
            suffix += 1
        used_video_ids.add(video_id)

        if video.has_attr("src"):
            video["src"] = resolve_rel(video["src"], source_dir, root_prefix)
        if video.has_attr("poster"):
            video["poster"] = resolve_rel(video["poster"], source_dir, root_prefix)

        if videos_out is not None and src_repo_rel:
            figure = video.find_parent("figure")
            if figure is None:
                figure = soup.new_tag("figure", attrs={"class": "prose-figure prose-video-figure"})
                video.replace_with(figure)
                figure.append(video)
            else:
                classes = list(figure.get("class") or [])
                for cls in ("prose-figure", "prose-video-figure"):
                    if cls not in classes:
                        classes.append(cls)
                figure["class"] = classes

            figure["id"] = f"video-{video_id}"
            figure["data-video-id"] = video_id
            video["data-video-id"] = video_id

            cap_el = figure.find("figcaption")
            caption_text = cap_el.get_text(" ", strip=True) if cap_el else ""

            actions_soup = BeautifulSoup(video_actions_html(video_id, lang), "html.parser")
            figure.append(actions_soup)

            probe = probe_video_metadata(ROOT / src_repo_rel)
            videos_out.append(
                {
                    "id": video_id,
                    "src_rel": src_repo_rel,
                    "poster_rel": poster_repo_rel,
                    "mime_type": mime_type,
                    "caption": caption_text,
                    "width": probe["width"],
                    "height": probe["height"],
                    "duration_iso": probe["duration_iso"],
                }
            )

    for source in soup.find_all("source", src=True):
        source["src"] = resolve_rel(source["src"], source_dir, root_prefix)

    for img in list(soup.find_all("img", src=True)):
        resolved_src = resolve_rel(img["src"], source_dir, root_prefix)
        img["src"] = resolved_src
        img["loading"] = "lazy"

        parent = img.parent
        if parent and parent.name == "p" and len(parent.find_all(recursive=False)) == 1:
            has_text = any(
                isinstance(c, NavigableString) and str(c).strip() != ""
                for c in parent.contents
            )
            if not has_text:
                fig = soup.new_tag("figure", attrs={"class": "prose-figure"})
                link = soup.new_tag(
                    "a",
                    href=resolved_src,
                    target="_blank",
                    rel="noopener noreferrer",
                )
                img.extract()
                link.append(img)
                fig.append(link)
                alt = (img.get("alt") or "").strip()
                if alt:
                    cap = soup.new_tag("figcaption")
                    cap.string = alt
                    fig.append(cap)
                parent.replace_with(fig)

    return str(soup)


def theme_toggle_svg() -> str:
    return """        <div class="tema-toggle-container">
          <svg class="icone-tema" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="5"></circle>
            <line x1="12" y1="1" x2="12" y2="3"></line>
            <line x1="12" y1="21" x2="12" y2="23"></line>
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
            <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
            <line x1="1" y1="12" x2="3" y2="12"></line>
            <line x1="21" y1="12" x2="23" y2="12"></line>
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
            <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
          </svg>
          <label class="switch" for="toggle-tema" aria-label="Alternar tema escuro/claro">
            <input type="checkbox" id="toggle-tema" checked>
            <span class="slider"></span>
          </label>
          <svg class="icone-tema" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
        </div>"""


def person_jsonld_obj() -> dict:
    return {
        "@type": "Person",
        "name": AUTHOR_NAME,
        "alternateName": AUTHOR_ALT,
        "url": f"{SITE_URL}/",
        "image": f"{SITE_URL}/img/foto_josedercysilva.jpg",
        "jobTitle": "Computer Engineering Undergraduate & Systems / Fullstack Developer",
        "affiliation": {
            "@type": "CollegeOrUniversity",
            "name": "Universidade Federal do Amazonas (UFAM)",
        },
        "sameAs": SAME_AS,
        "knowsAbout": KNOWS_ABOUT,
    }


def write_posts_data_js(posts: list[dict]) -> None:
    js_entries = []
    for p in posts:
        entry = {
            "slug": p["slug"],
            "pubDate": p["pubDate"],
            "tags": p["tags"],
            "pt": p["pt"],
            "en": p["en"],
        }
        js_entries.append(entry)
    content = (
        "// Gerado automaticamente por scripts/build.py a partir de posts/posts.json\n"
        f"export const POSTS = {json.dumps(js_entries, ensure_ascii=False, indent=2)};\n"
    )
    (ROOT / "js" / "posts-data.js").write_text(content, encoding="utf-8")


def write_projects_data_js(projects: list[dict]) -> None:
    content = (
        "// Gerado automaticamente por scripts/build.py a partir de posts/projects.json\n"
        f"export const PROJECTS = {json.dumps(projects, ensure_ascii=False, indent=2)};\n"
    )
    (ROOT / "js" / "projects-data.js").write_text(content, encoding="utf-8")


def repo_icon_svg() -> str:
    return (
        '<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">'
        '<path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/>'
        "</svg>"
    )


def project_links_html(proj: dict, lang: str, root_prefix: str = "") -> str:
    info = proj[lang]
    gh_label = "GitHub ↗"
    art_label = "Artigo →" if lang == "pt" else "Article →"
    demo_label = f"{info.get('demoLabel', 'Simulador' if lang == 'pt' else 'Simulator')} →"
    video_label = f"{info.get('videoLabel', 'Vídeo' if lang == 'pt' else 'Video')} →"

    pills = [
        f'<a href="{html.escape(proj["repoUrl"], quote=True)}" target="_blank" rel="noopener noreferrer" class="project-link-pill primary">{gh_label}</a>'
    ]
    if proj.get("articleSlug"):
        art_href = f"{root_prefix}{lang}/{proj['articleSlug']}/"
        pills.append(f'<a href="{art_href}" class="project-link-pill">{art_label}</a>')
    if proj.get("demoUrl"):
        demo_href = f"{root_prefix}{proj['demoUrl']}"
        pills.append(f'<a href="{demo_href}" class="project-link-pill">{demo_label}</a>')
    if proj.get("articleSlug") and proj.get("videoId"):
        vid_href = f"{root_prefix}{lang}/{proj['articleSlug']}/video/{proj['videoId']}/"
        pills.append(f'<a href="{vid_href}" class="project-link-pill">{video_label}</a>')
    return '<div class="project-card-links">' + "".join(pills) + "</div>"


def github_octocat_svg() -> str:
    return (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path fill-rule="evenodd" clip-rule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"/>'
        "</svg>"
    )


def link_chain_svg() -> str:
    return (
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path>'
        '<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path>'
        "</svg>"
    )


def render_pinned_projects_html(projects: list[dict], lang: str = "pt") -> str:
    pinned = [p for p in projects if p.get("pinned", True)]
    cards = []
    for p in pinned:
        info = p[lang]
        short_name = p["repo"].split("/")[-1]
        primary_lang = p.get("primaryLanguage") or (p.get("languages") or [""])[0]
        lang_color = p.get("languageColor") or "#64ffda"
        cards.append(
            f"""        <a href="{html.escape(p['repoUrl'], quote=True)}" target="_blank" rel="noopener noreferrer" class="gitprofile-project-card">
          <div>
            <div class="gp-card-title">{link_chain_svg()}<span>{html.escape(short_name)}</span></div>
            <p class="gp-card-desc">{html.escape(info['shortDesc'])}</p>
          </div>
          <div class="gp-card-meta">
            <span>GitHub ↗</span>
            <span class="gp-lang"><span class="gp-lang-dot" style="background: {html.escape(lang_color, quote=True)};"></span>{html.escape(primary_lang)}</span>
          </div>
        </a>"""
        )
    return "\n".join(cards)


def build_article_page(post: dict, lang: str) -> tuple[str, list[dict]]:
    slug = post["slug"]
    info = post[lang]
    other_lang = "en" if lang == "pt" else "pt"
    has_other = other_lang in post

    html_lang = "pt-BR" if lang == "pt" else "en"
    canonical_url = f"{SITE_URL}/{lang}/{slug}/"
    alt_url_abs = f"{SITE_URL}/{other_lang}/{slug}/"
    alt_url_rel = f"../../{other_lang}/{slug}/"
    og_image_abs = f"{SITE_URL}/{post.get('ogImage', 'img/foto_josedercysilva.jpg')}"

    nav_brand = "Artigos" if lang == "pt" else "Articles"
    nav_home = "Início" if lang == "pt" else "Home"
    nav_projects = "Projetos" if lang == "pt" else "Projects"
    nav_about = "Sobre" if lang == "pt" else "About"
    nav_archive = "Publicações" if lang == "pt" else "Publications"
    projects_href = "../../projetos.html" if lang == "pt" else "../../en/projects/"
    about_href = "../../sobre.html" if lang == "pt" else "../../en/about/"
    back_text = "← Voltar para todos os artigos" if lang == "pt" else "← Back to all articles"
    trans_text = "🌐 Read this article in English →" if lang == "pt" else "🌐 Leia este artigo em Português →"
    footer_text = (
        "José Dercy • Construído com foco em simplicidade e conteúdo técnico."
        if lang == "pt"
        else "José Dercy • Built with focus on simplicity and technical substance."
    )

    date_formatted = format_date(post["pubDate"], lang, "long")
    tags_html = "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in post.get("tags", []))

    md_path = ROOT / info["file"]
    source_dir = str(Path(info["file"]).parent)
    videos: list[dict] = []
    body_html = render_markdown(
        md_path,
        source_dir=source_dir,
        root_prefix="../../",
        lang=lang,
        videos_out=videos,
        default_poster_rel=post.get("ogImage", "img/foto_josedercysilva.jpg"),
    )

    ld_article = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": info["title"],
        "description": info["description"],
        "inLanguage": html_lang,
        "datePublished": post["pubDate"],
        "dateModified": post["pubDate"],
        "url": canonical_url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical_url},
        "image": og_image_abs,
        "keywords": ", ".join(post.get("tags", [])),
        "author": person_jsonld_obj(),
    }
    if post.get("repoUrl"):
        ld_article["codeRepository"] = post["repoUrl"]
    if videos:
        ld_videos = []
        for v in videos:
            v_obj = {
                "@type": "VideoObject",
                "name": v["caption"] or info["title"],
                "description": v["caption"] or info["description"],
                "thumbnailUrl": f"{SITE_URL}/{v['poster_rel']}",
                "contentUrl": f"{SITE_URL}/{v['src_rel']}",
                "uploadDate": format_iso_datetime(post["pubDate"]),
            }
            if v.get("duration_iso"):
                v_obj["duration"] = v["duration_iso"]
            ld_videos.append(v_obj)
        ld_article["video"] = ld_videos

    hreflang_links = [
        f'  <link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/pt/{slug}/">',
        f'  <link rel="alternate" hreflang="en" href="{SITE_URL}/en/{slug}/">',
        f'  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/{slug}/">',
    ]
    article_tags_meta = "\n".join(
        f'  <meta property="article:tag" content="{html.escape(t)}">' for t in post.get("tags", [])
    )
    pt_active = " ativo" if lang == "pt" else ""
    en_active = " ativo" if lang == "en" else ""
    trans_btn = (
        f'<a href="{alt_url_rel}" id="post-translation-btn" class="tag" '
        f'style="text-decoration: none; font-size: 0.8rem; padding: 0.3rem 0.7rem; cursor: pointer;">'
        f"{trans_text}</a>"
        if has_other
        else ""
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(info['title'])} | {AUTHOR_NAME}</title>
  <meta name="description" content="{html.escape(info['description'])}">
  <meta name="author" content="{AUTHOR_FULL} (José Dercy Silva)">
  <meta name="keywords" content="{html.escape(', '.join(post.get('tags', [])))}">
  <link rel="canonical" href="{canonical_url}">
{chr(10).join(hreflang_links)}
  <link rel="alternate" type="application/rss+xml" title="{AUTHOR_NAME} RSS Feed" href="{SITE_URL}/feed.xml">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="{AUTHOR_NAME}">
  <meta property="og:locale" content="{'pt_BR' if lang == 'pt' else 'en_US'}">
  <meta property="og:locale:alternate" content="{'en_US' if lang == 'pt' else 'pt_BR'}">
  <meta property="og:title" content="{html.escape(info['title'])}">
  <meta property="og:description" content="{html.escape(info['description'])}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="{og_image_abs}">
  <meta property="article:published_time" content="{post['pubDate']}">
  <meta property="article:author" content="{AUTHOR_FULL}">
{article_tags_meta}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(info['title'])}">
  <meta name="twitter:description" content="{html.escape(info['description'])}">
  <meta name="twitter:image" content="{og_image_abs}">
  <script type="application/ld+json">
  {json.dumps(ld_article, ensure_ascii=False, indent=2)}
  </script>
  <link rel="stylesheet" href="../../css/style.css?v={CSS_VER}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body data-static-page="post" data-page-lang="{lang}" data-alt-url="{alt_url_rel}">

  <!-- ==================== CABEÇALHO / NAVEGAÇÃO ==================== -->
  <header>
    <div class="container nav-container">
      <a href="../../index.html#publicacoes" id="nav-brand" class="brand-title"><span data-i18n="nav.brand">{nav_brand}</span><span class="accent-char">.</span></a>
      <nav>
        <a href="../../index.html" id="nav-home" data-i18n="nav.home">{nav_home}</a>
        <a href="{projects_href}" id="nav-projects" data-i18n="nav.projects">{nav_projects}</a>
        <a href="../../arquivo.html" id="nav-archive" data-i18n="nav.archive">{nav_archive}</a>
        <a href="{about_href}" id="nav-about" data-i18n="nav.about">{nav_about}</a>

        <!-- Seletor de Idioma -->
        <div class="seletor-idioma">
          <button id="btn-lang-pt" class="btn-idioma{pt_active}" type="button" aria-label="Português">PT</button>
          <button id="btn-lang-en" class="btn-idioma{en_active}" type="button" aria-label="English">EN</button>
        </div>

        <!-- Interruptor de Tema (Sol - Pílula Verde - Lua) -->
{theme_toggle_svg()}
      </nav>
    </div>
  </header>

  <!-- ==================== LEITOR DE ARTIGO ==================== -->
  <main class="container">
    <article>
      <div style="margin-bottom: 2rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 0.5rem;">
          <a href="../../index.html" id="post-back-link" data-i18n="post.back" style="font-family: var(--font-mono); font-size: 0.85rem; display: inline-flex; align-items: center; gap: 0.3rem;">
            {back_text}
          </a>

          {trans_btn}
        </div>

        <div id="post-date" style="font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.5rem;">
          {date_formatted}
        </div>

        <h1 id="post-title" style="color: var(--text-heading); font-size: 2.2rem; line-height: 1.25; margin-bottom: 1rem;">
          {html.escape(info['title'])}
        </h1>

        <p id="post-desc" style="color: var(--text-muted); font-size: 1.1rem; line-height: 1.5; margin-bottom: 1.25rem;">
          {html.escape(info['description'])}
        </p>

        <div id="post-tags" class="post-tags">
          {tags_html}
        </div>
      </div>

      <hr style="border: none; border-top: 1px solid var(--border-color); margin-bottom: 2.5rem;" />

      <!-- Conteúdo do Markdown pré-renderizado -->
      <div id="post-body" class="prose">
{body_html}
      </div>
    </article>
  </main>

  <!-- ==================== RODAPÉ ==================== -->
  <footer>
    <div class="container">
      <p id="footer-text" data-i18n="footer.text">{footer_text}</p>
    </div>
  </footer>

  <!-- Scripts -->
  <script src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/highlight.min.js"></script>
  <script src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/languages/verilog.min.js"></script>
  <script type="module" src="../../js/main.js?v={JS_VER}"></script>
</body>
</html>
"""
    return html_doc, videos


def build_video_share_page(post: dict, lang: str, video: dict, has_alt_lang: bool) -> str:
    slug = post["slug"]
    info = post[lang]
    video_id = video["id"]
    other_lang = "en" if lang == "pt" else "pt"
    html_lang = "pt-BR" if lang == "pt" else "en"

    canonical_url = f"{SITE_URL}/{lang}/{slug}/video/{video_id}/"
    article_url_abs = f"{SITE_URL}/{lang}/{slug}/"
    article_rel = f"../../?video={video_id}"
    article_anchor_rel = f"../../#video-{video_id}"
    root_prefix = "../../../../"

    video_title = video["caption"] or info["title"]
    video_desc = (
        f"Assista ao vídeo e leia o artigo completo: {info['title']}"
        if lang == "pt"
        else f"Watch the video and read the full article: {info['title']}"
    )
    poster_abs = f"{SITE_URL}/{video['poster_rel']}"
    video_abs = f"{SITE_URL}/{video['src_rel']}"
    poster_rel = f"{root_prefix}{video['poster_rel']}"
    video_rel = f"{root_prefix}{video['src_rel']}"

    read_btn = "Ler artigo completo →" if lang == "pt" else "Read full article →"
    redirect_msg = (
        "Abrindo o vídeo no artigo..."
        if lang == "pt"
        else "Opening video in the article..."
    )

    hreflang_lines = []
    if has_alt_lang:
        hreflang_lines = [
            f'  <link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/pt/{slug}/video/{video_id}/">',
            f'  <link rel="alternate" hreflang="en" href="{SITE_URL}/en/{slug}/video/{video_id}/">',
            f'  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/{slug}/video/{video_id}/">',
        ]

    dim_meta = []
    if video.get("width"):
        dim_meta.append(f'  <meta property="og:video:width" content="{video["width"]}">')
    if video.get("height"):
        dim_meta.append(f'  <meta property="og:video:height" content="{video["height"]}">')

    ld_video: dict = {
        "@context": "https://schema.org",
        "@type": "VideoObject",
        "name": video_title,
        "description": video_desc,
        "thumbnailUrl": poster_abs,
        "contentUrl": video_abs,
        "embedUrl": canonical_url,
        "uploadDate": format_iso_datetime(post["pubDate"]),
        "inLanguage": html_lang,
        "author": person_jsonld_obj(),
        "isPartOf": {
            "@type": "TechArticle",
            "headline": info["title"],
            "url": article_url_abs,
        },
    }
    if video.get("duration_iso"):
        ld_video["duration"] = video["duration_iso"]

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(video_title)} | {AUTHOR_NAME}</title>
  <meta name="description" content="{html.escape(video_desc)}">
  <meta name="author" content="{AUTHOR_FULL} (José Dercy Silva)">
  <link rel="canonical" href="{canonical_url}">
{chr(10).join(hreflang_lines)}
  <meta property="og:type" content="video.other">
  <meta property="og:site_name" content="{AUTHOR_NAME}">
  <meta property="og:locale" content="{'pt_BR' if lang == 'pt' else 'en_US'}">
  <meta property="og:title" content="{html.escape(video_title)}">
  <meta property="og:description" content="{html.escape(video_desc)}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="{poster_abs}">
  <meta property="og:video" content="{video_abs}">
  <meta property="og:video:secure_url" content="{video_abs}">
  <meta property="og:video:type" content="{html.escape(video['mime_type'])}">
{chr(10).join(dim_meta)}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(video_title)}">
  <meta name="twitter:description" content="{html.escape(video_desc)}">
  <meta name="twitter:image" content="{poster_abs}">
  <script type="application/ld+json">
  {json.dumps(ld_video, ensure_ascii=False, indent=2)}
  </script>
  <script>window.location.replace({json.dumps(article_rel)});</script>
  <link rel="stylesheet" href="{root_prefix}css/style.css?v={CSS_VER}">
</head>
<body>
  <main class="container" style="padding: 3rem 1.5rem;">
    <p style="font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-muted); margin-bottom: 1rem;">{redirect_msg}</p>
    <figure class="prose-figure prose-video-figure">
      <video controls muted playsinline preload="metadata" poster="{poster_rel}" style="width: 100%; border-radius: 8px; border: 1px solid var(--border-color); background: #000;">
        <source src="{video_rel}" type="{html.escape(video['mime_type'])}">
      </video>
      <figcaption>{html.escape(video_title)}</figcaption>
      <div class="video-actions-bar">
        <a href="{article_anchor_rel}" class="video-action-btn">{read_btn}</a>
      </div>
    </figure>
  </main>
</body>
</html>
"""


def build_about_page(lang: str) -> str:
    is_pt = lang == "pt"
    html_lang = "pt-BR" if is_pt else "en"
    root_prefix = "" if is_pt else "../../"
    canonical_url = f"{SITE_URL}/sobre.html" if is_pt else f"{SITE_URL}/en/about/"
    alt_url_rel = "en/about/" if is_pt else "../../sobre.html"

    title = (
        f"Sobre Mim | {AUTHOR_NAME} ({AUTHOR_FULL})"
        if is_pt
        else f"About Me | {AUTHOR_NAME} ({AUTHOR_FULL})"
    )
    desc = (
        "José Dercy Silva (UFAM): trajetória e projetos em C/C++17, Kernel Linux PREEMPT_RT, Verilog/FPGA (MIPS), PIM/CXL (CENT) e desenvolvimento web."
        if is_pt
        else "José Dercy Silva (UFAM): background and projects in C/C++17, Linux PREEMPT_RT, Verilog/FPGA (MIPS), Processing-in-Memory (CENT/CXL), and web."
    )

    nav_brand = "Artigos" if is_pt else "Articles"
    nav_home = "Início" if is_pt else "Home"
    nav_projects = "Projetos" if is_pt else "Projects"
    nav_about = "Sobre" if is_pt else "About"
    nav_archive = "Publicações" if is_pt else "Publications"
    projects_href = "projetos.html" if is_pt else "../../en/projects/"
    about_href = "sobre.html" if is_pt else "./"
    back_text = "← Voltar para a página inicial" if is_pt else "← Back to home page"
    trans_text = "🌐 Read this page in English →" if is_pt else "🌐 Leia esta página em Português →"
    h1_text = "Sobre Mim" if is_pt else "About Me"
    subtitle = (
        "Estudante de Engenharia na UFAM • Desenvolvimento Fullstack de ponta a ponta & Sistemas de Baixo Nível"
        if is_pt
        else "Engineering Student at UFAM • End-to-End Fullstack Development & Low-Level Systems"
    )
    photo_alt = "Foto de José Dercy" if is_pt else "Photo of José Dercy"
    email_label = "E-mail" if is_pt else "Email"
    footer_text = (
        "José Dercy • Construído com foco em simplicidade e conteúdo técnico."
        if is_pt
        else "José Dercy • Built with focus on simplicity and technical substance."
    )

    body_html = render_markdown(
        ROOT / "posts" / "sobre" / f"{lang}.md",
        source_dir="posts/sobre",
        root_prefix=root_prefix,
    )

    ld_profile = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": canonical_url,
        "inLanguage": html_lang,
        "mainEntity": person_jsonld_obj(),
    }

    pt_active = " ativo" if is_pt else ""
    en_active = " ativo" if not is_pt else ""

    html_doc = f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="author" content="{AUTHOR_FULL} (José Dercy Silva)">
  <link rel="canonical" href="{canonical_url}">
  <link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/sobre.html">
  <link rel="alternate" hreflang="en" href="{SITE_URL}/en/about/">
  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/about/">
  <link rel="alternate" type="application/rss+xml" title="{AUTHOR_NAME} RSS Feed" href="{SITE_URL}/feed.xml">
  <meta property="og:type" content="profile">
  <meta property="og:site_name" content="{AUTHOR_NAME}">
  <meta property="og:locale" content="{'pt_BR' if is_pt else 'en_US'}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">
  <script type="application/ld+json">
  {json.dumps(ld_profile, ensure_ascii=False, indent=2)}
  </script>
  <link rel="stylesheet" href="{root_prefix}css/style.css?v={CSS_VER}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body data-static-page="about" data-page-lang="{lang}" data-alt-url="{alt_url_rel}">

  <!-- ==================== CABEÇALHO / NAVEGAÇÃO ==================== -->
  <header>
    <div class="container nav-container">
      <a href="{root_prefix}index.html#publicacoes" id="nav-brand" class="brand-title"><span data-i18n="nav.brand">{nav_brand}</span><span class="accent-char">.</span></a>
      <nav>
        <a href="{root_prefix}index.html" id="nav-home" data-i18n="nav.home">{nav_home}</a>
        <a href="{projects_href}" id="nav-projects" data-i18n="nav.projects">{nav_projects}</a>
        <a href="{root_prefix}arquivo.html" id="nav-archive" data-i18n="nav.archive">{nav_archive}</a>
        <a href="{about_href}" id="nav-about" class="active" data-i18n="nav.about">{nav_about}</a>

        <!-- Seletor de Idioma -->
        <div class="seletor-idioma">
          <button id="btn-lang-pt" class="btn-idioma{pt_active}" type="button" aria-label="Português">PT</button>
          <button id="btn-lang-en" class="btn-idioma{en_active}" type="button" aria-label="English">EN</button>
        </div>

        <!-- Interruptor de Tema (Sol - Pílula Verde - Lua) -->
{theme_toggle_svg()}
      </nav>
    </div>
  </header>

  <!-- ==================== LEITOR / ARTIGO DE SOBRE MIM ==================== -->
  <main class="container" id="about-page-container">
    <article>
      <div style="margin-bottom: 2rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 0.5rem;">
          <a href="{root_prefix}index.html" id="about-back-link" data-i18n="about.back" style="font-family: var(--font-mono); font-size: 0.85rem; display: inline-flex; align-items: center; gap: 0.3rem;">
            {back_text}
          </a>

          <!-- Botão para alternar idioma dinamicamente -->
          <a href="{alt_url_rel}" id="about-translation-btn" class="tag" style="text-decoration: none; font-size: 0.8rem; padding: 0.3rem 0.7rem; cursor: pointer;">
            {trans_text}
          </a>
        </div>

        <div class="about-hero">
          <div class="about-hero-text">
            <h1 id="about-title" data-i18n="about.title" style="color: var(--text-heading); font-size: 2.2rem; line-height: 1.25; margin-bottom: 1rem; font-weight: 700;">
              {h1_text}
            </h1>

            <p id="about-desc" data-i18n="about.desc" style="color: var(--text-muted); font-size: 1.1rem; line-height: 1.5; margin-bottom: 1.25rem;">
              {html.escape(subtitle)}
            </p>

            <div class="social-links-row about-social-row">
              <a href="https://github.com/josedercysilva" target="_blank" rel="me noopener noreferrer" class="social-circle-btn btn-github" aria-label="GitHub">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                  <path fill-rule="evenodd" clip-rule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"/>
                </svg>
              </a>
              <a href="https://www.linkedin.com/in/josedercysilva" target="_blank" rel="me noopener noreferrer" class="social-circle-btn btn-linkedin" aria-label="LinkedIn">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                  <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/>
                </svg>
              </a>
              <a href="mailto:josedercysilva@gmail.com" class="social-circle-btn btn-email" aria-label="{email_label}">
                <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path>
                  <polyline points="22,6 12,13 2,6"></polyline>
                </svg>
              </a>
            </div>

            <div class="post-tags">
              <span class="tag">#ufam</span>
              <span class="tag" data-i18n="about.tag.engineering">{'#engenharia' if is_pt else '#engineering'}</span>
              <span class="tag" data-i18n="about.tag.lowLevel">{'#baixo-nivel' if is_pt else '#low-level'}</span>
              <span class="tag">#c</span>
              <span class="tag">#verilog</span>
              <span class="tag" data-i18n="about.tag.linuxKernel">{'#kernel-linux' if is_pt else '#linux-kernel'}</span>
              <span class="tag">#fullstack</span>
              <span class="tag">#pim</span>
            </div>
          </div>

          <div class="about-hero-photo-col">
            <img src="{root_prefix}img/foto_josedercysilva.jpg?v=2" alt="{photo_alt}" class="about-photo" width="165" height="165" loading="eager">
          </div>
        </div>
      </div>

      <hr style="border: none; border-top: 1px solid var(--border-color); margin-bottom: 2.5rem;" />

      <!-- Conteúdo pré-renderizado de posts/sobre/{lang}.md -->
      <div id="about-body" class="prose">
{body_html}
      </div>
    </article>
  </main>

  <!-- ==================== RODAPÉ ==================== -->
  <footer>
    <div class="container">
      <p id="footer-text" data-i18n="footer.text">{footer_text}</p>
    </div>
  </footer>

  <!-- Scripts -->
  <script src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/highlight.min.js"></script>
  <script type="module" src="{root_prefix}js/main.js?v={JS_VER}"></script>
</body>
</html>
"""
    return html_doc


def build_projects_page(projects: list[dict], lang: str) -> str:
    is_pt = lang == "pt"
    html_lang = "pt-BR" if is_pt else "en"
    root_prefix = "" if is_pt else "../../"
    canonical_url = f"{SITE_URL}/projetos.html" if is_pt else f"{SITE_URL}/en/projects/"
    alt_url_rel = "en/projects/" if is_pt else "../../projetos.html"

    title = (
        f"Projetos | {AUTHOR_NAME} ({AUTHOR_FULL})"
        if is_pt
        else f"Projects | {AUTHOR_NAME} ({AUTHOR_FULL})"
    )
    desc = (
        "Projetos open-source de José Dercy: processador MIPS em Verilog/FPGA (DE10-Lite), runtime C++17/PyTorch para CENT (PIM/CXL) e tempo real em C99/PREEMPT_RT."
        if is_pt
        else "Open-source projects by José Dercy: pipelined MIPS CPU in Verilog/FPGA (DE10-Lite), C++17/PyTorch CENT PIM/CXL runtime, and C99/PREEMPT_RT real-time control."
    )

    nav_brand = "Artigos" if is_pt else "Articles"
    nav_home = "Início" if is_pt else "Home"
    nav_projects = "Projetos" if is_pt else "Projects"
    nav_archive = "Publicações" if is_pt else "Publications"
    nav_about = "Sobre" if is_pt else "About"
    projects_href = "projetos.html" if is_pt else "./"
    about_href = "sobre.html" if is_pt else "../../en/about/"
    back_text = "← Voltar para a página inicial" if is_pt else "← Back to home"
    trans_text = "🌐 View this page in English →" if is_pt else "🌐 Ver esta página em Português →"
    h1_text = "Projetos" if is_pt else "Projects"
    subtitle = (
        "Repositórios e implementações técnicas em Arquitetura de Hardware (Verilog/MIPS/FPGA), Sistemas de Baixo Nível (C/C++17, PIM/CXL, PyTorch) e Engenharia de Software."
        if is_pt
        else "Open-source repositories and technical implementations in Hardware Architecture (Verilog/MIPS/FPGA), Low-Level Systems (C/C++17, PIM/CXL, PyTorch), and Software Engineering."
    )
    more_gh = (
        "Explorar todos os repositórios no GitHub →"
        if is_pt
        else "Explore all repositories on GitHub →"
    )
    footer_text = (
        "José Dercy • Construído com foco em simplicidade e conteúdo técnico."
        if is_pt
        else "José Dercy • Built with focus on simplicity and technical substance."
    )

    cards_html = []
    ld_items = []
    for idx, p in enumerate(projects, 1):
        info = p[lang]
        highlights_html = "".join(f"<li>{html.escape(h)}</li>" for h in info.get("highlights", []))
        tags_html = "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in p.get("tags", []))
        cards_html.append(
            f"""        <article class="project-detail-card" id="proj-{html.escape(p['id'], quote=True)}">
          <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
            <span class="project-category-badge">{html.escape(info['category'])}</span>
            <span class="project-year">{html.escape(p.get('year', ''))}</span>
          </div>
          <div class="project-card-repo-row">
            <a href="{html.escape(p['repoUrl'], quote=True)}" target="_blank" rel="noopener noreferrer" class="project-repo-link">
              {repo_icon_svg()}
              <span>{html.escape(p['repo'])}</span>
            </a>
          </div>
          <h2 class="project-detail-title">{html.escape(info['title'])}</h2>
          <p class="project-detail-desc">{html.escape(info['description'])}</p>
          <ul class="project-highlights">{highlights_html}</ul>
          <div class="post-tags">{tags_html}</div>
          {project_links_html(p, lang, root_prefix=root_prefix)}
        </article>"""
        )

        ld_items.append(
            {
                "@type": "ListItem",
                "position": idx,
                "item": {
                    "@type": "SoftwareSourceCode",
                    "name": info["title"],
                    "description": info["description"],
                    "codeRepository": p["repoUrl"],
                    "programmingLanguage": p.get("languages", []),
                    "keywords": ", ".join(p.get("tags", [])),
                    "license": f"https://opensource.org/licenses/{p.get('license', 'MIT')}",
                    "author": person_jsonld_obj(),
                },
            }
        )

    ld_page = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": title,
        "description": desc,
        "url": canonical_url,
        "inLanguage": html_lang,
        "author": person_jsonld_obj(),
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": ld_items,
        },
    }

    pt_active = " ativo" if is_pt else ""
    en_active = " ativo" if not is_pt else ""

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="author" content="{AUTHOR_FULL} (José Dercy Silva)">
  <link rel="canonical" href="{canonical_url}">
  <link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/projetos.html">
  <link rel="alternate" hreflang="en" href="{SITE_URL}/en/projects/">
  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/projects/">
  <link rel="alternate" type="application/rss+xml" title="{AUTHOR_NAME} RSS Feed" href="{SITE_URL}/feed.xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{AUTHOR_NAME}">
  <meta property="og:locale" content="{'pt_BR' if is_pt else 'en_US'}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">
  <script type="application/ld+json">
  {json.dumps(ld_page, ensure_ascii=False, indent=2)}
  </script>
  <link rel="stylesheet" href="{root_prefix}css/style.css?v={CSS_VER}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body data-static-page="projects" data-page-lang="{lang}" data-alt-url="{alt_url_rel}">

  <!-- ==================== CABEÇALHO / NAVEGAÇÃO ==================== -->
  <header>
    <div class="container nav-container">
      <a href="{root_prefix}index.html#publicacoes" id="nav-brand" class="brand-title"><span data-i18n="nav.brand">{nav_brand}</span><span class="accent-char">.</span></a>
      <nav>
        <a href="{root_prefix}index.html" id="nav-home" data-i18n="nav.home">{nav_home}</a>
        <a href="{projects_href}" id="nav-projects" class="active" data-i18n="nav.projects">{nav_projects}</a>
        <a href="{root_prefix}arquivo.html" id="nav-archive" data-i18n="nav.archive">{nav_archive}</a>
        <a href="{about_href}" id="nav-about" data-i18n="nav.about">{nav_about}</a>

        <!-- Seletor de Idioma -->
        <div class="seletor-idioma">
          <button id="btn-lang-pt" class="btn-idioma{pt_active}" type="button" aria-label="Português">PT</button>
          <button id="btn-lang-en" class="btn-idioma{en_active}" type="button" aria-label="English">EN</button>
        </div>

        <!-- Interruptor de Tema (Sol - Pílula Verde - Lua) -->
{theme_toggle_svg()}
      </nav>
    </div>
  </header>

  <!-- ==================== LISTA DE PROJETOS ==================== -->
  <main class="container" id="projects-page-container">
    <div style="margin-bottom: 2rem;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 0.5rem;">
        <a href="{root_prefix}index.html" id="projects-back-link" data-i18n="projects.back" style="font-family: var(--font-mono); font-size: 0.85rem; display: inline-flex; align-items: center; gap: 0.3rem;">
          {back_text}
        </a>

        <a href="{alt_url_rel}" id="projects-translation-btn" class="tag" style="text-decoration: none; font-size: 0.8rem; padding: 0.3rem 0.7rem; cursor: pointer;">
          {trans_text}
        </a>
      </div>

      <h1 id="projects-title" data-i18n="projects.title" style="color: var(--text-heading); font-size: 2.2rem; line-height: 1.2; margin-bottom: 0.5rem;">
        {h1_text}
      </h1>
      <p id="projects-desc" data-i18n="projects.desc" style="color: var(--text-muted); font-size: 1.05rem;">
        {html.escape(subtitle)}
      </p>
    </div>

    <hr style="border: none; border-top: 1px solid var(--border-color); margin-bottom: 2.5rem;" />

    <div class="projects-list">
{chr(10).join(cards_html)}
    </div>

    <div class="archive-action-container" style="margin-top: 2.5rem;">
      <a href="https://github.com/josedercysilva?tab=repositories" target="_blank" rel="me noopener noreferrer" class="archive-btn">{more_gh}</a>
    </div>
  </main>

  <!-- ==================== RODAPÉ ==================== -->
  <footer>
    <div class="container">
      <p id="footer-text" data-i18n="footer.text">{footer_text}</p>
    </div>
  </footer>

  <!-- Scripts -->
  <script type="module" src="{root_prefix}js/main.js?v={JS_VER}"></script>
</body>
</html>
"""


def update_index_html(posts: list[dict], projects: list[dict]) -> None:
    posts_sorted = sorted(posts, key=lambda p: p["pubDate"], reverse=True)
    recent = posts_sorted[:10]

    s_data = UI_SKILLS["pt"]
    cols_html = "\n".join(
        f"""      <div class="skills-editorial-col">
        <h4 class="skills-editorial-col-title">{col['title']}</h4>
        <ul class="skills-editorial-list">
          {"".join(f'<li>{html.escape(item)}</li>' for item in col['items'])}
        </ul>
      </div>"""
        for col in s_data["columns"]
    )
    skills_inner = f"""      <div class="skills-editorial-label">{s_data['label']}</div>
      <div class="skills-editorial-grid">
{cols_html}
      </div>"""

    cards_html = "\n".join(
        f"""        <a href="pt/{p['slug']}/" class="post-card">
          <div class="post-card-date">{format_date(p['pubDate'], 'pt', 'long')}</div>
          <div class="post-card-title">{html.escape(p['pt']['title'])}</div>
          <div class="post-card-desc">{html.escape(p['pt']['description'])}</div>
          <div class="post-tags">{"".join(f'<span class="tag">#{html.escape(t)}</span>' for t in p.get('tags', []))}</div>
        </a>"""
        for p in recent
    )

    ld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            person_jsonld_obj(),
            {
                "@type": "WebSite",
                "name": f"{AUTHOR_NAME} — Publicações & Portfólio",
                "url": f"{SITE_URL}/",
                "inLanguage": ["pt-BR", "en"],
                "author": {"@type": "Person", "name": AUTHOR_FULL},
            },
        ],
    }

    idx_path = ROOT / "index.html"
    src = idx_path.read_text(encoding="utf-8")

    # Ensure OpenGraph / RSS / hreflang + updated JSON-LD in <head>
    head_block = f"""  <link rel="canonical" href="{SITE_URL}/">
  <link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/">
  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/">
  <link rel="alternate" type="application/rss+xml" title="{AUTHOR_NAME} RSS Feed" href="{SITE_URL}/feed.xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{AUTHOR_NAME}">
  <meta property="og:title" content="{AUTHOR_NAME} | Engenharia de Software Fullstack &amp; Sistemas de Baixo Nível">
  <meta property="og:description" content="Portfólio técnico de {AUTHOR_NAME} ({AUTHOR_FULL} / José Dercy Silva) — Engenharia de Software Fullstack, APIs, Linguagem C, C++17, Kernel Linux e Arquitetura de Hardware na UFAM.">
  <meta property="og:url" content="{SITE_URL}/">
  <meta property="og:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{AUTHOR_NAME} | Engenharia de Software Fullstack &amp; Sistemas de Baixo Nível">
  <meta name="twitter:image" content="{SITE_URL}/img/foto_josedercysilva.jpg">"""

    src = re.sub(
        r'  <link rel="canonical" href="https://josedercysilva\.github\.io/">[\s\S]*?(?=\n  <meta name="google-site-verification")',
        head_block,
        src,
        count=1,
    )
    src = re.sub(
        r'<script type="application/ld\+json">[\s\S]*?</script>',
        f'<script type="application/ld+json">\n  {json.dumps(ld_graph, ensure_ascii=False, indent=2)}\n  </script>',
        src,
        count=1,
    )
    src = re.sub(
        r'<section id="skills-section" class="skills-editorial-section">[\s\S]*?</section>',
        f'<section id="skills-section" class="skills-editorial-section">\n{skills_inner}\n    </section>',
        src,
        count=1,
    )
    pinned_projects = [p for p in projects if p.get("pinned", True)]
    pinned_cards_html = render_pinned_projects_html(projects, lang="pt")
    projects_section_inner = f"""      <div class="showcase-box-header">
        <div class="showcase-box-heading">
          <span class="showcase-icon-badge" aria-hidden="true">{github_octocat_svg()}</span>
          <div>
            <h3 class="showcase-box-title" data-i18n="section.projects">Projetos no GitHub</h3>
            <div id="section-projects-subtitle" class="showcase-box-subtitle">Principais repositórios em destaque ({len(pinned_projects)})</div>
          </div>
        </div>
        <a href="projetos.html" id="projects-cta-btn" class="showcase-see-all">Ver todos →</a>
      </div>

      <div id="pinned-projects-grid" class="pinned-projects-grid">
{pinned_cards_html}
      </div>"""

    src = re.sub(
        r'<section id="projetos"[^>]*>[\s\S]*?</section>',
        f'<section id="projetos" class="showcase-box" style="margin: 1.75rem 0 2.25rem; scroll-margin-top: 2rem;">\n{projects_section_inner}\n    </section>',
        src,
        count=1,
    )
    src = re.sub(
        r'<span id="section-recent-counter" class="section-counter">.*?</span>',
        f'<span id="section-recent-counter" class="section-counter">Exibindo {len(recent)} de {len(posts_sorted)} artigos</span>',
        src,
        count=1,
    )
    src = re.sub(
        r'<div id="recent-posts-list">[\s\S]*?</div>\s*\n\s*<!-- Botão para o arquivo completo -->',
        f'<div id="recent-posts-list">\n{cards_html}\n      </div>\n\n      <!-- Botão para o arquivo completo -->',
        src,
        count=1,
    )
    src = re.sub(
        r'(<a href="arquivo\.html" id="archive-cta-btn" class="archive-btn">)[\s\S]*?(</a>)',
        rf'\1Ver Todos os Artigos ({len(posts_sorted)}) →\2',
        src,
        count=1,
    )
    src = re.sub(r'js/main\.js\?v=\d+', f'js/main.js?v={JS_VER}', src)
    src = re.sub(r'css/style\.css\?v=\d+', f'css/style.css?v={CSS_VER}', src)
    idx_path.write_text(src, encoding="utf-8")


def update_arquivo_html(posts: list[dict]) -> None:
    posts_sorted = sorted(posts, key=lambda p: p["pubDate"], reverse=True)
    by_year: dict[str, list[dict]] = {}
    for p in posts_sorted:
        by_year.setdefault(p["pubDate"].split("-")[0], []).append(p)

    years_html_parts = []
    for year in sorted(by_year.keys(), reverse=True):
        rows = []
        for p in by_year[year]:
            tags = "".join(
                f'<span class="tag" style="font-size: 0.7rem; padding: 0.1rem 0.5rem;">#{html.escape(t)}</span>'
                for t in p.get("tags", [])
            )
            rows.append(
                f"""          <a href="pt/{p['slug']}/" class="archive-row">
            <div>
              <span class="archive-row-title">{html.escape(p['pt']['title'])}</span>
              <div style="margin-top: 0.4rem; display: flex; gap: 0.4rem; flex-wrap: wrap;">{tags}</div>
            </div>
            <span class="archive-row-date">{format_date(p['pubDate'], 'pt', 'short')}</span>
          </a>"""
            )
        years_html_parts.append(
            f"""        <div style="margin-bottom: 3rem;">
          <h2 style="font-family: var(--font-mono); color: var(--accent); font-size: 1.3rem; margin-bottom: 1rem; border-bottom: 1px solid var(--border-color); padding-bottom: 0.3rem;">
            {year}
          </h2>
          <div>
{chr(10).join(rows)}
          </div>
        </div>"""
        )

    arq_path = ROOT / "arquivo.html"
    src = arq_path.read_text(encoding="utf-8")
    src = re.sub(
        r'<p id="archive-desc" style="color: var\(--text-muted\); font-size: 1\.05rem;">[\s\S]*?</p>',
        f'<p id="archive-desc" style="color: var(--text-muted); font-size: 1.05rem;">\n        Índice cronológico de todos os artigos técnicos, relatórios de arquitetura e notas de engenharia ({len(posts_sorted)} publicações).\n      </p>',
        src,
        count=1,
    )
    src = re.sub(
        r'<div id="archive-years-container">[\s\S]*?</div>\s*</main>',
        f'<div id="archive-years-container">\n{chr(10).join(years_html_parts)}\n    </div>\n  </main>',
        src,
        count=1,
    )
    src = re.sub(r'js/main\.js\?v=\d+', f'js/main.js?v={JS_VER}', src)
    src = re.sub(r'css/style\.css\?v=\d+', f'css/style.css?v={CSS_VER}', src)
    arq_path.write_text(src, encoding="utf-8")


def update_post_html(posts: list[dict]) -> None:
    links = "\n".join(
        f'          <li><a href="pt/{p["slug"]}/">{html.escape(p["pt"]["title"])} (PT)</a> · '
        f'<a href="en/{p["slug"]}/">{html.escape(p["en"]["title"])} (EN)</a></li>'
        for p in posts
    )
    noscript_block = (
        f'<div id="post-body" class="prose">\n'
        f'        <p style="color: var(--text-muted); font-family: var(--font-mono);">Redirecionando para o artigo...</p>\n'
        f'        <noscript>\n'
        f'          <p>Versões estáticas disponíveis:</p>\n'
        f'          <ul>\n{links}\n          </ul>\n'
        f'        </noscript>\n'
        f'      </div>'
    )
    post_path = ROOT / "post.html"
    src = post_path.read_text(encoding="utf-8")
    src = re.sub(
        r'<div id="post-body" class="prose">[\s\S]*?</div>\s*</article>',
        f'{noscript_block}\n    </article>',
        src,
        count=1,
    )
    src = re.sub(r'js/main\.js\?v=\d+', f'js/main.js?v={JS_VER}', src)
    src = re.sub(r'css/style\.css\?v=\d+', f'css/style.css?v={CSS_VER}', src)
    post_path.write_text(src, encoding="utf-8")


def _source_lastmod(*paths: Path, fallback: str) -> str:
    dates = [fallback]
    for p in paths:
        if p.exists():
            dates.append(datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d"))
    return max(dates)


def write_sitemap(posts: list[dict], projects: list[dict] | None = None) -> None:
    latest_date = max(p["pubDate"] for p in posts) if posts else "2026-12-13"
    about_pt_date = _source_lastmod(ROOT / "posts" / "sobre" / "pt.md", fallback=latest_date)
    about_en_date = _source_lastmod(ROOT / "posts" / "sobre" / "en.md", fallback=latest_date)
    projects_date = _source_lastmod(ROOT / "posts" / "projects.json", fallback=latest_date)
    home_date = max(latest_date, projects_date)
    urls = [
        f"""  <url>
    <loc>{SITE_URL}/</loc>
    <lastmod>{home_date}</lastmod>
    <priority>1.0</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/sobre.html</loc>
    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/sobre.html"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/en/about/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/about/"/>
    <lastmod>{about_pt_date}</lastmod>
    <priority>0.8</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/en/about/</loc>
    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/sobre.html"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/en/about/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/about/"/>
    <lastmod>{about_en_date}</lastmod>
    <priority>0.8</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/projetos.html</loc>
    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/projetos.html"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/en/projects/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/projects/"/>
    <lastmod>{projects_date}</lastmod>
    <priority>0.9</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/en/projects/</loc>
    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/projetos.html"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/en/projects/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/projects/"/>
    <lastmod>{projects_date}</lastmod>
    <priority>0.9</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/arquivo.html</loc>
    <lastmod>{latest_date}</lastmod>
    <priority>0.7</priority>
  </url>""",
    ]

    for p in posts:
        slug = p["slug"]
        for lang in ("pt", "en"):
            urls.append(
                f"""  <url>
    <loc>{SITE_URL}/{lang}/{slug}/</loc>
    <xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/pt/{slug}/"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/en/{slug}/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/{slug}/"/>
    <lastmod>{p['pubDate']}</lastmod>
    <priority>0.9</priority>
  </url>"""
            )

    urls.append(
        f"""  <url>
    <loc>{SITE_URL}/posts/mips-pipeline-verilog/simulador/simulador_de10_lite.html</loc>
    <lastmod>2026-12-13</lastmod>
    <priority>0.7</priority>
  </url>"""
    )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def write_feed_xml(posts: list[dict]) -> None:
    posts_sorted = sorted(posts, key=lambda p: p["pubDate"], reverse=True)
    items = []
    for p in posts_sorted:
        for lang in ("pt", "en"):
            info = p[lang]
            url = f"{SITE_URL}/{lang}/{p['slug']}/"
            cats = "\n      ".join(f"<category>{html.escape(t)}</category>" for t in p.get("tags", []))
            items.append(
                f"""    <item>
      <title>{html.escape(info['title'])}</title>
      <link>{url}</link>
      <guid isPermaLink="true">{url}</guid>
      <pubDate>{format_rfc822(p['pubDate'])}</pubDate>
      <description>{html.escape(info['description'])}</description>
      {cats}
    </item>"""
            )

    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{AUTHOR_NAME} — Publicações Técnicas (PT/EN)</title>
    <link>{SITE_URL}/</link>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>Relatórios técnicos de sistemas de baixo nível, C/C++17, Kernel Linux, arquitetura de hardware (Verilog/FPGA) e engenharia fullstack por {AUTHOR_FULL} (José Dercy Silva).</description>
    <language>pt-BR</language>
{chr(10).join(items)}
  </channel>
</rss>
"""
    (ROOT / "feed.xml").write_text(rss, encoding="utf-8")


def write_llms_txt(posts: list[dict], projects: list[dict] | None = None) -> None:
    lines = [
        f"# {AUTHOR_NAME} ({AUTHOR_FULL} / José Dercy Silva)",
        "",
        "> Computer Engineering undergraduate at UFAM (Manaus, Brazil). Technical portfolio and engineering reports covering low-level systems (C/C++17, Linux Kernel, POSIX real-time), hardware architecture (Verilog HDL, Intel MAX 10 FPGA, Processing-in-Memory / CXL 3.0), and fullstack web development.",
        "",
        "## Profiles & Repositories",
        "- Website: https://josedercysilva.github.io/",
        "- GitHub: https://github.com/josedercysilva",
        "- LinkedIn: https://www.linkedin.com/in/josedercysilva",
        "- TabNews: https://www.tabnews.com.br/josedercysilva",
        "- DEV Community: https://dev.to/josedercysilva",
        "- Hacker News: https://news.ycombinator.com/user?id=josedercysilva",
        "",
        "## About",
        f"- [Sobre Mim (PT-BR)]({SITE_URL}/sobre.html): Full engineering background and projects ([Markdown]({SITE_URL}/posts/sobre/pt.md))",
        f"- [About Me (EN)]({SITE_URL}/en/about/): Full engineering background and projects ([Markdown]({SITE_URL}/posts/sobre/en.md))",
        "",
        "## Featured Open-Source Projects",
        f"- [Projetos (PT-BR)]({SITE_URL}/projetos.html) / [Projects (EN)]({SITE_URL}/en/projects/): Technical portfolio of open-source repositories",
    ]
    for proj in (projects or []):
        langs = ", ".join(proj.get("languages", []))
        info_en = proj["en"]
        art_note = f" | [Article]({SITE_URL}/en/{proj['articleSlug']}/)" if proj.get("articleSlug") else ""
        lines.append(
            f"- [{proj['repo']}]({proj['repoUrl']}) ({langs}): {info_en['shortDesc']}{art_note}"
        )
    lines.extend([
        "",
        "## Technical Articles",
    ])
    for p in sorted(posts, key=lambda x: x["pubDate"], reverse=True):
        slug = p["slug"]
        lines.append(
            f"- [{p['en']['title']} (EN)]({SITE_URL}/en/{slug}/) ([Markdown]({SITE_URL}/{p['en']['file']})): {p['en']['description']}"
        )
        lines.append(
            f"- [{p['pt']['title']} (PT-BR)]({SITE_URL}/pt/{slug}/) ([Markdown]({SITE_URL}/{p['pt']['file']})): {p['pt']['description']}"
        )
    lines.extend([
        "",
        "## Interactive Demos",
        f"- [Terasic DE10-Lite MIPS Pipeline Live Simulator]({SITE_URL}/posts/mips-pipeline-verilog/simulador/simulador_de10_lite.html): Cycle-accurate browser simulator reproducing HEX5..HEX0, LEDR[9:0], and 431-cycle BCD execution from Icarus Verilog RTL traces.",
        "",
    ])
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    posts = json.loads((ROOT / "posts" / "posts.json").read_text(encoding="utf-8"))
    projects_file = ROOT / "posts" / "projects.json"
    projects = json.loads(projects_file.read_text(encoding="utf-8")) if projects_file.exists() else []

    write_posts_data_js(posts)
    write_projects_data_js(projects)

    total_video_pages = 0
    for p in posts:
        videos_by_lang: dict[str, list[dict]] = {}
        for lang in ("pt", "en"):
            if lang not in p:
                continue
            out_dir = ROOT / lang / p["slug"]
            out_dir.mkdir(parents=True, exist_ok=True)
            article_html, videos = build_article_page(p, lang)
            (out_dir / "index.html").write_text(article_html, encoding="utf-8")
            videos_by_lang[lang] = videos

        for lang, videos in videos_by_lang.items():
            other_lang = "en" if lang == "pt" else "pt"
            other_ids = {v["id"] for v in videos_by_lang.get(other_lang, [])}
            for v in videos:
                v_dir = ROOT / lang / p["slug"] / "video" / v["id"]
                v_dir.mkdir(parents=True, exist_ok=True)
                (v_dir / "index.html").write_text(
                    build_video_share_page(p, lang, v, has_alt_lang=(v["id"] in other_ids)),
                    encoding="utf-8",
                )
                total_video_pages += 1

    (ROOT / "sobre.html").write_text(build_about_page("pt"), encoding="utf-8")
    en_about_dir = ROOT / "en" / "about"
    en_about_dir.mkdir(parents=True, exist_ok=True)
    (en_about_dir / "index.html").write_text(build_about_page("en"), encoding="utf-8")

    (ROOT / "projetos.html").write_text(build_projects_page(projects, "pt"), encoding="utf-8")
    en_projects_dir = ROOT / "en" / "projects"
    en_projects_dir.mkdir(parents=True, exist_ok=True)
    (en_projects_dir / "index.html").write_text(build_projects_page(projects, "en"), encoding="utf-8")

    update_index_html(posts, projects)
    update_arquivo_html(posts)
    update_post_html(posts)
    write_sitemap(posts, projects)
    write_feed_xml(posts)
    write_llms_txt(posts, projects)
    print(f"Built {len(posts)} posts (PT + EN), {len(projects)} projects (PT + EN), {total_video_pages} video share pages, about pages, index, archive, sitemap.xml, feed.xml, and llms.txt.")


if __name__ == "__main__":
    main()
