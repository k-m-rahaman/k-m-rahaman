#!/usr/bin/env python3
"""
Apple Frosted Obsidian Glass GitHub Profile Generator for k-m-rahaman.
- Layered frosted obsidian glass with curved studio reflections, micro-grain & specular rims
- Icon-free mineral-gradient project plates wired to verified live repo slugs (zero top lines)
- Real 52-week Contribution Activity Area Spline Graph (exact counts from GraphQL or GitHub tooltips)
- Distinct color-coded language breakdown with segmented bar + per-language progress bars
- Zero invented numbers, hides stars < 5, and writes no timestamps to prevent daily bot commits
"""

from __future__ import annotations

import base64
import html
import io
import os
import re
from datetime import date
from pathlib import Path
from typing import Any

import requests

try:
    from fontTools.subset import Options as SubsetOptions
    from fontTools.subset import Subsetter
    from fontTools.ttLib import TTFont

    HAS_FONTTOOLS = True
except Exception:
    HAS_FONTTOOLS = False

try:
    import brotli  # noqa: F401

    HAS_BROTLI = True
except Exception:
    HAS_BROTLI = False

# ---------------------------------------------------------------------------
# Palette & Verified Profile Configuration
# ---------------------------------------------------------------------------
USERNAME = os.getenv("GITHUB_USERNAME", "k-m-rahaman")
GITHUB_TOKEN = os.getenv("PROFILE_TOKEN") or os.getenv("GITHUB_TOKEN") or ""
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "assets"
README_PATH = ROOT_DIR / "README.md"
FONT_CACHE_DIR = ROOT_DIR / "scripts" / ".font-cache"

TEXT_MAIN = "#F4F4F5"
TEXT_SEC = "#A1A6B0"
TEXT_LABEL = "#7A8294"
ACCENT = "#5EEAD4"
ACCENT_ALT = "#38BDF8"
PLATINUM = "#C9CDD3"
TRACK = "rgba(255,255,255,0.09)"
DIVIDER = "rgba(255,255,255,0.09)"

# Distinct, refined colors for every language in your repositories
LANG_COLORS = {
    "Python": "#5EEAD4",           # Ice Teal
    "C": "#94A3B8",                # Brushed Silver
    "Java": "#E06C75",             # Muted Crimson
    "TypeScript": "#60A5FA",       # Cobalt Blue
    "JavaScript": "#F5C451",       # Warm Gold
    "HTML": "#F28B66",             # Warm Coral
    "CSS": "#A78BFA",              # Soft Lavender
    "C++": "#F472B6",              # Rose
    "Jupyter Notebook": "#FB923C", # Amber
    "Shell": "#34D399",            # Emerald
    "PowerShell": "#38BDF8",       # Sky Blue
    "SQL": "#22D3EE",              # Cyan
}
FALLBACK_LANG_PALETTE = ["#5EEAD4", "#60A5FA", "#E06C75", "#F5C451", "#F28B66", "#A78BFA"]

FONT_SOURCES = {
    "sans": (
        "Inter-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
    ),
    "mono": (
        "JetBrainsMono-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    ),
}

FONT_SANS = '"InterVar", -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif'
FONT_MONO = '"JetBrainsVar", "SF Mono", ui-monospace, Menlo, Consolas, monospace'

CONTACTS = [
    ("contact-repositories", "Repositories", "repo"),
    ("contact-linkedin", "LinkedIn", "linkedin"),
    ("contact-email", "Email", "mail"),
]

# Verified exact repository names from your live GitHub account
PROJECTS = [
    {
        "slug": "project-ocula",
        "repo": "CodeAlpha_ObjectDetectionTracking",
        "index": "01 / OBJECT DETECTION",
        "title": "Ocula",
        "line1": "Multi-object detection and tracking across",
        "line2": "video built with YOLOv8n and ByteTrack.",
        "stack": "Python · YOLOv8n · ByteTrack",
        "grad_start": "#ECFDFB",
        "grad_end": "#5EEAD4",
        "glow": "#5EEAD4",
    },
    {
        "slug": "project-verba",
        "repo": "CodeAlpha_LanguageTranslationTool",
        "index": "02 / TRANSLATION APP",
        "title": "Verba",
        "line1": "Multilingual translation tool with document",
        "line2": "support, history, and a frosted glass UI.",
        "stack": "JavaScript · Python · FastAPI",
        "grad_start": "#EFF5FF",
        "grad_end": "#8AB4F8",
        "glow": "#8AB4F8",
    },
    {
        "slug": "project-ecolens",
        "repo": "Ecolens",
        "index": "03 / CAMPUS SUSTAINABILITY",
        "title": "EcoLens",
        "line1": "AI-assisted waste sorting web app with fast",
        "line2": "image checks and multilingual guidance.",
        "stack": "JavaScript · ONNX · YOLOv8-Nano",
        "grad_start": "#F0FAF0",
        "grad_end": "#A7D7A0",
        "glow": "#A7D7A0",
    },
    {
        "slug": "project-dronemap",
        "repo": "DroneMap_AI_2.0",
        "index": "04 / MAPPING PROTOTYPE",
        "title": "DroneMap AI",
        "line1": "Aerial imagery prototype for detecting building",
        "line2": "footprints and exporting survey features.",
        "stack": "Python · ML · Mapping",
        "grad_start": "#FDF6EC",
        "grad_end": "#E3C08D",
        "glow": "#E3C08D",
    },
]

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""


# ---------------------------------------------------------------------------
# Font Subsetting & Base64 WOFF2 Embedding
# ---------------------------------------------------------------------------
class FontEmbedder:
    def __init__(self) -> None:
        self.raw_fonts: dict[str, bytes] = {}
        self.cache: dict[tuple[str, str], str] = {}
        if not HAS_FONTTOOLS:
            return
        FONT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        for key, (filename, url) in FONT_SOURCES.items():
            path = FONT_CACHE_DIR / filename
            if not path.exists():
                try:
                    resp = requests.get(url, timeout=25)
                    resp.raise_for_status()
                    path.write_bytes(resp.content)
                except Exception:
                    continue
            self.raw_fonts[key] = path.read_bytes()

    def css(self, corpus: str) -> str:
        if not HAS_FONTTOOLS or not self.raw_fonts:
            return ""
        chars = "".join(sorted(set(corpus + "0123456789.,k%★↗·/:-+—@&() ")))
        blocks = []
        for key, family in (("sans", "InterVar"), ("mono", "JetBrainsVar")):
            raw = self.raw_fonts.get(key)
            if not raw:
                continue
            ck = (key, chars)
            if ck not in self.cache:
                try:
                    font = TTFont(io.BytesIO(raw))
                    opts = SubsetOptions()
                    opts.flavor = "woff2" if HAS_BROTLI else None
                    opts.desubroutinize = True
                    opts.layout_features = ["kern", "tnum"]
                    subsetter = Subsetter(options=opts)
                    subsetter.populate(text=chars)
                    subsetter.subset(font)
                    buf = io.BytesIO()
                    font.save(buf)
                    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                    mime = "font/woff2" if HAS_BROTLI else "font/ttf"
                    fmt = "woff2" if HAS_BROTLI else "truetype"
                    self.cache[ck] = (
                        f"@font-face{{font-family:'{family}';font-style:normal;font-weight:100 900;"
                        f"font-display:block;src:url(data:{mime};base64,{b64}) format('{fmt}');}}"
                    )
                except Exception:
                    self.cache[ck] = ""
            if self.cache[ck]:
                blocks.append(self.cache[ck])
        return "\n    ".join(blocks)


# ---------------------------------------------------------------------------
# Live GitHub Data Fetching (Exact Public Counts + GraphQL)
# ---------------------------------------------------------------------------
def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int, int]:
    if not days:
        return 0, 0, 0
    longest = run = active_days = 0
    for d in days:
        active = (d.get("count") or 0) > 0 or (d.get("level") or 0) > 0
        if active:
            active_days += 1
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    current = 0
    idx = len(days) - 1
    if idx >= 0 and not ((days[idx].get("count") or 0) > 0 or (days[idx].get("level") or 0) > 0):
        idx -= 1
    while idx >= 0 and ((days[idx].get("count") or 0) > 0 or (days[idx].get("level") or 0) > 0):
        current += 1
        idx -= 1
    return current, longest, active_days


def group_into_weeks(days: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    weeks: list[list[dict[str, Any]]] = []
    cur_week: list[dict[str, Any]] = []
    for d in days:
        if d["weekday"] == 0 and cur_week:
            weeks.append(cur_week)
            cur_week = []
        cur_week.append(d)
    if cur_week:
        weeks.append(cur_week)
    return weeks


def fetch_public_contributions(headers: dict[str, str]) -> dict[str, Any] | None:
    """Fetch your exact public 370-day contribution counts & levels directly from github.com."""
    try:
        resp = requests.get(
            f"https://github.com/users/{USERNAME}/contributions",
            headers={**headers, "Accept": "text/html"},
            timeout=20,
        )
        if not resp.ok:
            return None
        html_text = resp.text

        # Map each cell id -> exact daily count from GitHub's <tool-tip> tags
        counts_by_id: dict[str, int] = {}
        for attrs, body in re.findall(r"<tool-tip\b([^>]*)>(.*?)</tool-tip>", html_text, re.S):
            m_for = re.search(r'for="([^"]+)"', attrs)
            if not m_for:
                continue
            cid = m_for.group(1)
            clean_body = " ".join(body.split())
            m_num = re.search(r"(\d+)\s+contribution", clean_body)
            if m_num:
                counts_by_id[cid] = int(m_num.group(1))
            elif "No contribution" in clean_body:
                counts_by_id[cid] = 0

        parsed_days: list[dict[str, Any]] = []
        for attrs in re.findall(r"<td\b([^>]*)>", html_text, re.S):
            if "data-date=" not in attrs:
                continue
            m_date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', attrs)
            m_lvl = re.search(r'data-level="(\d+)"', attrs)
            m_id = re.search(r'id="([^"]+)"', attrs)
            if not m_date or not m_lvl:
                continue
            d_str = m_date.group(1)
            lvl = max(0, min(4, int(m_lvl.group(1))))
            dt = date.fromisoformat(d_str)
            sun_weekday = (dt.weekday() + 1) % 7
            cnt = counts_by_id.get(m_id.group(1)) if m_id else None
            parsed_days.append({"date": d_str, "level": lvl, "count": cnt, "weekday": sun_weekday})

        if not parsed_days:
            return None
        parsed_days.sort(key=lambda x: x["date"])

        m_total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text, re.S)
        total_header = int(m_total.group(1).replace(",", "")) if m_total else None
        has_exact_counts = all(d["count"] is not None for d in parsed_days)
        total_count = total_header if total_header is not None else (
            sum(d["count"] for d in parsed_days) if has_exact_counts else None
        )
        cur_s, long_s, active_days = compute_streaks(parsed_days)
        return {
            "weeks": group_into_weeks(parsed_days)[-52:],
            "total": total_count,
            "has_exact_counts": has_exact_counts,
            "current_streak": cur_s,
            "longest_streak": long_s,
            "active_days": active_days,
        }
    except Exception:
        return None


def fetch_github_data() -> dict[str, Any]:
    data: dict[str, Any] = {
        "public_repos": None,
        "contributions": None,
        "languages": None,
        "lang_basis": "Across owned repositories",
        "repo_stars": {},
    }
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "k-m-rahaman-profile-generator",
    }

    if GITHUB_TOKEN:
        try:
            resp = requests.post(
                "https://api.github.com/graphql",
                json={"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}},
                headers={**headers, "Authorization": f"Bearer {GITHUB_TOKEN}"},
                timeout=25,
            )
            resp.raise_for_status()
            payload = resp.json()
            if "errors" not in payload and payload.get("data", {}).get("user"):
                user = payload["data"]["user"]
                repos = user["repositories"]["nodes"]
                data["public_repos"] = user["repositories"]["totalCount"]
                data["repo_stars"] = {r["name"].lower(): r["stargazerCount"] for r in repos}

                lang_bytes: dict[str, int] = {}
                for r in repos:
                    if r["name"].lower() == USERNAME.lower():
                        continue
                    for edge in r["languages"]["edges"]:
                        lname = edge["node"]["name"]
                        lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
                if lang_bytes:
                    data["languages"] = lang_bytes
                    data["lang_basis"] = "By codebase bytes"

                cal = user["contributionsCollection"]["contributionCalendar"]
                raw_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
                if raw_days:
                    nz = [d["contributionCount"] for d in raw_days if d["contributionCount"] > 0]
                    mx = max(nz) if nz else 1
                    norm_days = []
                    for d in raw_days:
                        c = d["contributionCount"]
                        lvl = 0 if c == 0 else (1 if c / mx <= 0.25 else 2 if c / mx <= 0.50 else 3 if c / mx <= 0.75 else 4)
                        norm_days.append({"date": d["date"], "count": c, "level": lvl, "weekday": d["weekday"]})
                    cur_s, long_s, active_days = compute_streaks(norm_days)
                    data["contributions"] = {
                        "weeks": group_into_weeks(norm_days)[-52:],
                        "total": cal["totalContributions"],
                        "has_exact_counts": True,
                        "current_streak": cur_s,
                        "longest_streak": long_s,
                        "active_days": active_days,
                    }
                return data
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed ({exc}); using public GitHub endpoints.")

    try:
        u_resp = requests.get(f"https://api.github.com/users/{USERNAME}", headers=headers, timeout=15)
        if u_resp.ok and isinstance(u_resp.json().get("public_repos"), int):
            data["public_repos"] = u_resp.json()["public_repos"]
    except Exception:
        pass

    try:
        r_resp = requests.get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner",
            headers=headers,
            timeout=15,
        )
        if r_resp.ok:
            repos = [r for r in r_resp.json() if not r.get("fork")]
            lang_repo_counts: dict[str, int] = {}
            for r in repos:
                data["repo_stars"][r["name"].lower()] = r.get("stargazers_count", 0)
                if r["name"].lower() == USERNAME.lower():
                    continue
                lang = r.get("language")
                if lang:
                    lang_repo_counts[lang] = lang_repo_counts.get(lang, 0) + 1
            if lang_repo_counts:
                data["languages"] = lang_repo_counts
                data["lang_basis"] = f"By repository · {sum(lang_repo_counts.values())} repos"
    except Exception:
        pass

    data["contributions"] = fetch_public_contributions(headers)
    return data


# ---------------------------------------------------------------------------
# Frosted Liquid Glass Primitives + Monotone Cubic Spline
# ---------------------------------------------------------------------------
def esc(v: Any) -> str:
    return html.escape(str(v), quote=True)


def build_monotone_path(points: list[tuple[float, float]]) -> str:
    """Fritsch-Carlson monotone cubic Bezier spline: silky smooth, never dips below zero."""
    n = len(points)
    if n == 0:
        return ""
    if n == 1:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f}"
    if n == 2:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f} L {points[1][0]:.2f} {points[1][1]:.2f}"

    dx = [points[i + 1][0] - points[i][0] for i in range(n - 1)]
    dy = [points[i + 1][1] - points[i][1] for i in range(n - 1)]
    slopes = [dy[i] / dx[i] if dx[i] != 0 else 0.0 for i in range(n - 1)]

    tangents = [0.0] * n
    tangents[0] = slopes[0]
    tangents[-1] = slopes[-1]
    for i in range(1, n - 1):
        if slopes[i - 1] * slopes[i] <= 0:
            tangents[i] = 0.0
        else:
            tangents[i] = (slopes[i - 1] + slopes[i]) * 0.5

    for i in range(n - 1):
        if slopes[i] == 0.0:
            tangents[i] = 0.0
            tangents[i + 1] = 0.0
        else:
            a = tangents[i] / slopes[i]
            b = tangents[i + 1] / slopes[i]
            sq = a * a + b * b
            if sq > 9.0:
                tau = 3.0 / (sq ** 0.5)
                tangents[i] = tau * a * slopes[i]
                tangents[i + 1] = tau * b * slopes[i]

    cmds = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(n - 1):
        h = dx[i] / 3.0
        c1x = points[i][0] + h
        c1y = points[i][1] + tangents[i] * h
        c2x = points[i + 1][0] - h
        c2y = points[i + 1][1] - tangents[i + 1] * h
        cmds.append(f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {points[i + 1][0]:.2f} {points[i + 1][1]:.2f}")
    return " ".join(cmds)


def glass_defs(
    uid: str,
    glow_hex: str | None = None,
    glow_op: float = 0.17,
    glow_hex2: str | None = None,
    bloom_std: float = 4.2,
) -> str:
    """Rich Apple frosted obsidian glass shaders: translucent layers, micro-grain, top reflection & specular rim."""
    glow_1 = ""
    if glow_hex:
        glow_1 = f"""
        <radialGradient id="{uid}-ambient1" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="{glow_hex}" stop-opacity="{glow_op:.3f}"/>
          <stop offset="55%" stop-color="{glow_hex}" stop-opacity="{glow_op * 0.28:.3f}"/>
          <stop offset="100%" stop-color="{glow_hex}" stop-opacity="0"/>
        </radialGradient>
        """
    glow_2 = ""
    if glow_hex2:
        glow_2 = f"""
        <radialGradient id="{uid}-ambient2" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="{glow_hex2}" stop-opacity="{glow_op * 0.72:.3f}"/>
          <stop offset="60%" stop-color="{glow_hex2}" stop-opacity="{glow_op * 0.18:.3f}"/>
          <stop offset="100%" stop-color="{glow_hex2}" stop-opacity="0"/>
        </radialGradient>
        """
    return f"""
    <filter id="{uid}-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.80" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="saturate" values="0" in="n"/>
    </filter>
    <filter id="{uid}-bloom" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="{bloom_std}"/>
    </filter>
    <linearGradient id="{uid}-glass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#222938" stop-opacity="0.84"/>
      <stop offset="46%" stop-color="#141925" stop-opacity="0.89"/>
      <stop offset="100%" stop-color="#0C1018" stop-opacity="0.94"/>
    </linearGradient>
    <linearGradient id="{uid}-glaze" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.11"/>
      <stop offset="38%" stop-color="#FFFFFF" stop-opacity="0.032"/>
      <stop offset="68%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.36"/>
      <stop offset="28%" stop-color="#FFFFFF" stop-opacity="0.13"/>
      <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.20"/>
    </linearGradient>
    <linearGradient id="{uid}-top-spec" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="28%" stop-color="#FFFFFF" stop-opacity="0.44"/>
      <stop offset="72%" stop-color="#FFFFFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    {glow_1}
    {glow_2}
    """


def glass_panel(
    uid: str,
    w: float,
    h: float,
    rx: float,
    glow1: tuple[float, float, float, float] | None = None,
    glow2: tuple[float, float, float, float] | None = None,
) -> str:
    """Multi-layered frosted glass enclosure with internal light refraction, frosted grain & dual specular rim."""
    a1 = f'<ellipse cx="{glow1[0]}" cy="{glow1[1]}" rx="{glow1[2]}" ry="{glow1[3]}" fill="url(#{uid}-ambient1)"/>' if glow1 else ""
    a2 = f'<ellipse cx="{glow2[0]}" cy="{glow2[1]}" rx="{glow2[2]}" ry="{glow2[3]}" fill="url(#{uid}-ambient2)"/>' if glow2 else ""
    return f"""
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="url(#{uid}-glass)"/>
    <g clip-path="url(#{uid}-clip)">
      {a1}
      {a2}
      <!-- Curved Studio Glass Reflection Glaze -->
      <path d="M 0 0 H {w} V {h * 0.36:.1f} Q {w * 0.50:.1f} {h * 0.58:.1f} 0 {h * 0.24:.1f} Z" fill="url(#{uid}-glaze)"/>
      <!-- Subtle Frosted Glass Micro-Grain -->
      <rect x="0" y="0" width="{w}" height="{h}" filter="url(#{uid}-grain)" opacity="0.022"/>
    </g>
    <!-- Inner Frosted Edge Bevel -->
    <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{rx - 1}" fill="none" stroke="rgba(255,255,255,0.065)" stroke-width="1"/>
    <!-- Outer Diagonal Specular Glass Rim -->
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="url(#{uid}-border)" stroke-width="1"/>
    <!-- Crisp Top Catchlight -->
    <line x1="{rx + 8}" y1="0.8" x2="{w - rx - 8}" y2="0.8" stroke="url(#{uid}-top-spec)" stroke-width="1.2" stroke-linecap="round"/>
    """


# ---------------------------------------------------------------------------
# 1. Hero Frosted Glass Plate (Desktop 880x246 & Mobile 480x270)
# ---------------------------------------------------------------------------
def render_hero(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str:
    uid = "hero-m" if mobile else "hero-d"
    w, h, rx = (480, 270, 22) if mobile else (880, 246, 24)
    contrib = data["contributions"]

    metrics: list[tuple[str, str]] = []
    if data["public_repos"] is not None:
        metrics.append(("REPOSITORIES", f"{data['public_repos']} Public"))
    if contrib and contrib.get("total") is not None:
        metrics.append(("CONTRIBUTIONS (1Y)", f"{contrib['total']:,}"))
    if contrib and contrib.get("longest_streak", 0) > 0:
        cur_s = contrib["current_streak"]
        long_s = contrib["longest_streak"]
        streak_str = f"{cur_s}d · Best {long_s}d" if cur_s > 0 else f"Best {long_s}d"
        metrics.append(("STREAK", streak_str))

    corpus = (
        "AI INTERN CODEALPHA KOLKATA INDIA Kazi Mustafijur Rahaman "
        "B.Tech CSE (AI/ML) Aspiring AI Engineer Machine Learning Problem Solving Full Stack Development "
        "DEGREE Consistently building and learning @k-m-rahaman public repos UTC+5:30 "
        + " ".join(f"{k} {v}" for k, v in metrics)
    )
    font_css = embedder.css(corpus)

    if mobile:
        right_meta = (
            f"{contrib['total']:,} / 1Y"
            if (contrib and contrib.get("total") is not None)
            else (f"{data['public_repos']} repos" if data["public_repos"] is not None else "UTC+5:30")
        )
        body = f"""
        <g class="rise" style="animation-delay:0.05s">
          <rect x="24" y="22" width="180" height="25" rx="12.5" fill="rgba(255,255,255,0.065)" stroke="rgba(255,255,255,0.18)" stroke-width="1"/>
          <circle cx="38" cy="34.5" r="3" fill="{ACCENT}"/>
          <text x="49" y="38" font-family='{FONT_MONO}' font-size="9.6" font-weight="600" letter-spacing="0.9" fill="{TEXT_MAIN}">AI INTERN · CODEALPHA</text>
        </g>
        <g class="rise" style="animation-delay:0.14s">
          <text x="24" y="96" font-family='{FONT_SANS}' font-size="31" font-weight="700" letter-spacing="-0.9" fill="url(#{uid}-title)">Kazi Mustafijur Rahaman</text>
          <text x="24" y="131" font-family='{FONT_SANS}' font-size="14.2" fill="{TEXT_SEC}">B.Tech CSE (AI/ML) · Aspiring AI Engineer</text>
          <text x="24" y="155" font-family='{FONT_SANS}' font-size="14.2" fill="{TEXT_SEC}">Machine Learning, Problem Solving &amp; Full Stack.</text>
        </g>
        <line class="line-in" x1="24" y1="198" x2="456" y2="198" pathLength="1" stroke="{DIVIDER}" stroke-width="1"/>
        <g class="rise" style="animation-delay:0.24s">
          <text x="24" y="232" font-family='{FONT_MONO}' font-size="11.2" fill="{TEXT_LABEL}">@k-m-rahaman</text>
          <text x="456" y="232" text-anchor="end" font-family='{FONT_MONO}' font-size="11.2" fill="{TEXT_MAIN}">{esc(right_meta)}</text>
        </g>
        """
    else:
        if len(metrics) >= 2:
            strip_items = [("DEGREE", "B.Tech CSE (AI/ML)")] + metrics[:3]
            xs = [36, 290, 485, 695]
            strip_svg = "".join(
                f'<text x="{x}" y="203" font-family=\'{FONT_MONO}\' font-size="9.5" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">{esc(lbl)}</text>'
                f'<text x="{x}" y="223" font-family=\'{FONT_SANS}\' font-size="13.8" font-weight="600" fill="{TEXT_MAIN}">{esc(val)}</text>'
                for (lbl, val), x in zip(strip_items, xs)
            )
            bottom = f'<g class="rise" style="animation-delay:0.24s">{strip_svg}</g>'
        else:
            right_txt = f"{data['public_repos']} Public Repos · @k-m-rahaman" if data["public_repos"] is not None else "@k-m-rahaman"
            bottom = f"""
            <g class="rise" style="animation-delay:0.24s">
              <text x="36" y="213" font-family='{FONT_MONO}' font-size="10.2" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">DEGREE</text>
              <text x="98" y="213" font-family='{FONT_SANS}' font-size="13.4" font-weight="500" fill="{TEXT_MAIN}">B.Tech CSE (AI/ML) · Consistently building and learning</text>
              <text x="844" y="213" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{TEXT_LABEL}">{esc(right_txt)}</text>
            </g>
            """

        body = f"""
        <g class="rise" style="animation-delay:0.05s">
          <rect x="36" y="26" width="190" height="27" rx="13.5" fill="rgba(255,255,255,0.065)" stroke="rgba(255,255,255,0.18)" stroke-width="1"/>
          <circle cx="51" cy="39.5" r="3" fill="{ACCENT}"/>
          <text x="63" y="43" font-family='{FONT_MONO}' font-size="10" font-weight="600" letter-spacing="0.95" fill="{TEXT_MAIN}">AI INTERN · CODEALPHA</text>
          <text x="844" y="43" text-anchor="end" font-family='{FONT_MONO}' font-size="10.6" font-weight="500" letter-spacing="1.0" fill="{TEXT_LABEL}">KOLKATA, INDIA</text>
        </g>
        <g class="rise" style="animation-delay:0.14s">
          <text x="36" y="112" font-family='{FONT_SANS}' font-size="42" font-weight="700" letter-spacing="-1.25" fill="url(#{uid}-title)">Kazi Mustafijur Rahaman</text>
          <text x="36" y="147" font-family='{FONT_SANS}' font-size="15.2" font-weight="400" fill="{TEXT_SEC}">Aspiring AI Engineer — Exploring Machine Learning, Problem Solving &amp; Full Stack Development.</text>
        </g>
        <line class="line-in" x1="36" y1="181" x2="844" y2="181" pathLength="1" stroke="{DIVIDER}" stroke-width="1"/>
        {bottom}
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Kazi Mustafijur Rahaman — B.Tech CSE (AI/ML), Aspiring AI Engineer">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/></clipPath>
    {glass_defs(uid, glow_hex=ACCENT, glow_op=0.18, glow_hex2=ACCENT_ALT)}
    <linearGradient id="{uid}-title" x1="0%" y1="0%" x2="100%" y2="0%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="{TEXT_MAIN}"/>
      <stop offset="44%" stop-color="{TEXT_MAIN}"/>
      <stop offset="50%" stop-color="{ACCENT}"/>
      <stop offset="56%" stop-color="{TEXT_MAIN}"/>
      <stop offset="100%" stop-color="{TEXT_MAIN}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1.3 0;1.5 0;1.5 0" keyTimes="0;0.28;1" dur="9s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .rise {{ opacity: 0; animation: heroRise 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .line-in {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: drawLine 0.95s cubic-bezier(0.16, 1, 0.3, 1) 0.16s forwards; }}
    @keyframes heroRise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes drawLine {{ to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .rise {{ opacity: 1; animation: none; }}
      .line-in {{ stroke-dashoffset: 0; animation: none; }}
    }}
  </style>
  {glass_panel(uid, w, h, rx, glow1=(w - 110, 40, 270, 150), glow2=(120, h - 10, 240, 120))}
  {body}
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Frosted Glass Contact Plates (Platinum #C9CDD3 Icons)
# ---------------------------------------------------------------------------
def contact_icon(kind: str) -> str:
    if kind == "repo":
        return (
            f'<g fill="none" stroke="{PLATINUM}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="18" y="17.5" width="14" height="17" rx="2.5"/>'
            '<line x1="21.5" y1="22.5" x2="28.5" y2="22.5"/>'
            '<line x1="21.5" y1="26.5" x2="26.5" y2="26.5"/></g>'
        )
    if kind == "linkedin":
        return (
            f'<g fill="none" stroke="{PLATINUM}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="18" y="18.5" width="15" height="15" rx="3"/>'
            '<line x1="22.2" y1="25" x2="22.2" y2="29.5"/>'
            f'<circle cx="22.2" cy="22.2" r="0.6" fill="{PLATINUM}"/>'
            '<path d="M 25.5 29.5 V 25.2 C 25.5 24.1 29.2 24.1 29.2 26 V 29.5"/></g>'
        )
    return (
        f'<g fill="none" stroke="{PLATINUM}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="17.5" y="19.5" width="16" height="12.5" rx="2.5"/>'
        '<polyline points="19,21.5 25.5,26.8 32,21.5"/></g>'
    )


def render_contact(slug: str, label: str, kind: str, idx: int, embedder: FontEmbedder) -> str:
    font_css = embedder.css(f"{label} ↗")
    delay = 0.12 + idx * 0.06
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="284" height="52" viewBox="0 0 284 52" role="img" aria-label="{esc(label)}">
  <defs>
    <clipPath id="{slug}-clip"><rect x="0.5" y="0.5" width="283" height="51" rx="15"/></clipPath>
    {glass_defs(slug, glow_hex=PLATINUM, glow_op=0.08)}
  </defs>
  <style>
    {font_css}
    .in {{ opacity: 0; animation: fadeIn 0.65s cubic-bezier(0.16, 1, 0.3, 1) {delay:.2f}s forwards; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} }}
  </style>
  <g class="in">
    {glass_panel(slug, 284, 52, 15, glow1=(36, 26, 75, 36))}
    {contact_icon(kind)}
    <text x="44" y="30.5" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_MAIN}">{esc(label)}</text>
    <text x="266" y="30.5" text-anchor="end" font-family='{FONT_SANS}' font-size="14" fill="{TEXT_LABEL}">↗</text>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. Frosted Glass Project Plates (Zero Icons, Zero Top Lines, Mineral Titles)
# ---------------------------------------------------------------------------
def render_project(proj: dict[str, Any], stars: int | None, idx: int, embedder: FontEmbedder) -> str:
    uid = proj["slug"]
    show_stars = stars is not None and stars >= 5
    star_txt = f"★ {stars}" if show_stars else ""
    font_css = embedder.css(
        f"{proj['index']} {proj['title']} {proj['line1']} {proj['line2']} {proj['stack']} {star_txt} GitHub ↗"
    )
    delay = 0.14 + idx * 0.06
    star_svg = (
        f'<rect x="356" y="21" width="50" height="22" rx="11" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.16)" stroke-width="1"/>'
        f'<text x="381" y="35.5" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="10.2" font-weight="600" fill="{proj["grad_end"]}">{esc(star_txt)}</text>'
        if show_stars
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="432" height="190" viewBox="0 0 432 190" role="img" aria-label="{esc(proj['title'])} — {esc(proj['index'])}">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="431" height="189" rx="20"/></clipPath>
    {glass_defs(uid, glow_hex=proj['glow'], glow_op=0.17)}
    <linearGradient id="{uid}-title" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{proj['grad_start']}"/>
      <stop offset="100%" stop-color="{proj['grad_end']}"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .in {{ opacity: 0; animation: cardIn 0.72s cubic-bezier(0.16, 1, 0.3, 1) {delay:.2f}s forwards; }}
    @keyframes cardIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} }}
  </style>
  <g class="in">
    {glass_panel(uid, 432, 190, 20, glow1=(368, 28, 195, 120))}

    <text x="26" y="36" font-family='{FONT_MONO}' font-size="10.2" font-weight="600" letter-spacing="1.1" fill="{TEXT_LABEL}">{esc(proj['index'])}</text>
    {star_svg}

    <text x="26" y="75" font-family='{FONT_SANS}' font-size="26" font-weight="700" letter-spacing="-0.75" fill="url(#{uid}-title)">{esc(proj['title'])}</text>

    <text x="26" y="104" font-family='{FONT_SANS}' font-size="13.2" fill="{TEXT_SEC}">{esc(proj['line1'])}</text>
    <text x="26" y="123" font-family='{FONT_SANS}' font-size="13.2" fill="{TEXT_SEC}">{esc(proj['line2'])}</text>

    <line x1="26" y1="147" x2="406" y2="147" stroke="{DIVIDER}" stroke-width="1"/>
    <text x="26" y="170" font-family='{FONT_MONO}' font-size="10.6" fill="{TEXT_LABEL}">{esc(proj['stack'])}</text>
    <text x="406" y="170" text-anchor="end" font-family='{FONT_SANS}' font-size="11.8" font-weight="500" fill="{PLATINUM}">GitHub ↗</text>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 4. Apple Stocks-Style 52-Week Contribution Activity Spline Graph
# ---------------------------------------------------------------------------
def extract_month_markers(weeks: list[list[dict[str, Any]]], px_l: float, step: float, min_gap: float) -> list[tuple[float, str]]:
    out: list[tuple[float, str]] = []
    last_m = ""
    last_i = -99.0
    for wi, wk in enumerate(weeks):
        if not wk:
            continue
        try:
            m = date.fromisoformat(wk[0]["date"]).strftime("%b")
        except Exception:
            continue
        if m != last_m and (wi - last_i) >= min_gap:
            out.append((px_l + wi * step, m))
            last_m = m
            last_i = wi
    return out


def render_contributions(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str | None:
    contrib = data["contributions"]
    if not contrib or not contrib.get("weeks"):
        return None

    weeks = contrib["weeks"][-52:]
    exact = bool(contrib.get("has_exact_counts"))
    weekly_vals = [
        sum(d["count"] for d in wk) if exact else sum(d["level"] for d in wk)
        for wk in weeks
    ]
    max_v = max(weekly_vals) if weekly_vals else 0
    if max_v <= 0:
        return None

    uid = "con-m" if mobile else "con-d"
    if mobile:
        w, h, rx = 480, 276, 20
        px_l, px_r = 24.0, 456.0
        py_t, py_b = 88.0, 174.0
        min_month_gap = 7.5
        pad_x = 24.0
    else:
        w, h, rx = 880, 276, 22
        px_l, px_r = 52.0, 848.0
        py_t, py_b = 86.0, 178.0
        min_month_gap = 3.8
        pad_x = 28.0

    step = (px_r - px_l) / max(len(weekly_vals) - 1, 1)
    pts = [(px_l + i * step, py_b - (v / max_v) * (py_b - py_t)) for i, v in enumerate(weekly_vals)]
    peak_i = max(range(len(weekly_vals)), key=lambda i: weekly_vals[i])
    peak_x, peak_y = pts[peak_i]
    line_d = build_monotone_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.2f} {py_b:.2f} L {pts[0][0]:.2f} {py_b:.2f} Z"
    mid_y = (py_t + py_b) / 2.0

    # Peak label (strictly real: exact weekly commits if known, else peak month)
    try:
        peak_dt = date.fromisoformat(weeks[peak_i][0]["date"])
        peak_mon = peak_dt.strftime("%b %d").replace(" 0", " ")
        peak_mon_short = peak_dt.strftime("%b")
    except Exception:
        peak_mon = peak_mon_short = ""

    if exact:
        peak_pill_txt = f"Peak · {weekly_vals[peak_i]} / wk ({peak_mon})" if peak_mon else f"Peak · {weekly_vals[peak_i]} / wk"
    else:
        peak_pill_txt = f"Peak · {peak_mon_short}" if peak_mon_short else "Peak Activity"

    pill_w = max(86.0, len(peak_pill_txt) * 5.6 + 20.0)
    pill_x = max(px_l, min(px_r - pill_w, peak_x - pill_w / 2.0))
    pill_y = py_t - 30.0

    # Real header & bottom glass telemetry strip
    total = contrib.get("total")
    active_days = contrib.get("active_days", 0)
    long_s = contrib.get("longest_streak", 0)
    cur_s = contrib.get("current_streak", 0)

    right_header = (
    (f"{total:,} / last year" if mobile else f"{total:,} contributions in the last year")
    if total is not None
    else "52-week contribution trend"
)
    # Y-axis labels only when exact weekly counts are available (never fabricate scale)
    y_axis_svg = ""
    if exact and not mobile:
        y_axis_svg = (
            f'<text x="{px_l - 10:.1f}" y="{py_t + 3.5:.1f}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="9.2" fill="{TEXT_LABEL}">{max_v}</text>'
            f'<text x="{px_l - 10:.1f}" y="{mid_y + 3.5:.1f}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="9.2" fill="{TEXT_LABEL}">{max(1, max_v // 2)}</text>'
            f'<text x="{px_l - 10:.1f}" y="{py_b + 3.5:.1f}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="9.2" fill="{TEXT_LABEL}">0</text>'
        )

    months = extract_month_markers(weeks, px_l, step, min_month_gap)
    month_svg = "".join(
        f'<text x="{mx:.1f}" y="{py_b + 18:.1f}" font-family=\'{FONT_MONO}\' font-size="9.2" fill="{TEXT_LABEL}">{esc(ml)}</text>'
        for mx, ml in months
    )

    # Bottom 4 real stats inside recessed frosted strip
    stat_cells: list[tuple[str, str]] = []
    if total is not None:
        stat_cells.append(("TOTAL (1Y)", f"{total:,}"))
    if active_days > 0:
        stat_cells.append(("ACTIVE DAYS", f"{active_days} days"))
    if long_s > 0:
        stat_cells.append(("BEST STREAK", f"{long_s} days"))
    if cur_s > 0:
        stat_cells.append(("CURRENT STREAK", f"{cur_s} days"))
    elif total is not None:
        stat_cells.append(("WEEKLY AVG", f"{total / 52:.1f} / wk"))

    stats_svg = ""
    if stat_cells:
        shown = stat_cells[:3] if mobile else stat_cells[:4]
        col_span = (w - pad_x * 2) / len(shown)
        sy = h - 46
        items = []
        for idx, (lbl, val) in enumerate(shown):
            sx = pad_x + idx * col_span
            items.append(
                f'<text x="{sx:.1f}" y="{sy}" font-family=\'{FONT_MONO}\' font-size="9.2" font-weight="600" letter-spacing="0.9" fill="{TEXT_LABEL}">{esc(lbl)}</text>'
                f'<text x="{sx:.1f}" y="{sy + 20}" font-family=\'{FONT_SANS}\' font-size="14" font-weight="600" fill="{TEXT_MAIN}">{esc(val)}</text>'
            )
        stats_svg = (
            f'<line x1="{pad_x}" y1="{sy - 18}" x2="{w - pad_x}" y2="{sy - 18}" stroke="{DIVIDER}" stroke-width="1"/>'
            + "".join(items)
        )

    corpus = (
        f"CONTRIBUTION ACTIVITY {right_header} {peak_pill_txt} "
        "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec "
        + " ".join(f"{k} {v}" for k, v in stat_cells)
    )
    font_css = embedder.css(corpus)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="52-Week GitHub Contribution Activity Graph">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/></clipPath>
    {glass_defs(uid, glow_hex=ACCENT, glow_op=0.15, glow_hex2=ACCENT_ALT, bloom_std=4.5)}
    <linearGradient id="{uid}-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ACCENT_ALT}"/>
      <stop offset="45%" stop-color="{ACCENT}"/>
      <stop offset="100%" stop-color="#99F6E4"/>
    </linearGradient>
    <linearGradient id="{uid}-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{ACCENT}" stop-opacity="0.28"/>
      <stop offset="65%" stop-color="{ACCENT_ALT}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{ACCENT_ALT}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .spline {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: drawSpline 1.5s cubic-bezier(0.16, 1, 0.3, 1) 0.16s forwards; }}
    .area {{ opacity: 0; animation: fadeIn 0.85s ease 0.55s forwards; }}
    .peak-ui {{ opacity: 0; animation: popIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) 1.10s forwards; }}
    .peak-ring {{ transform-box: fill-box; transform-origin: center; animation: peakPing 2.8s ease-out 1.4s infinite; }}
    @keyframes drawSpline {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes fadeIn {{ to {{ opacity: 1; }} }}
    @keyframes popIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes peakPing {{ 0% {{ transform: scale(1); opacity: 0.72; }} 100% {{ transform: scale(2.8); opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .spline {{ stroke-dashoffset: 0; animation: none; }}
      .area, .peak-ui {{ opacity: 1; animation: none; }}
      .peak-ring {{ animation: none; opacity: 0; }}
    }}
  </style>

  {glass_panel(uid, w, h, rx, glow1=(w - 130, 32, 260, 125), glow2=(130, h - 24, 210, 100))}

  <!-- Header -->
  <text x="{pad_x:.0f}" y="35" font-family='{FONT_MONO}' font-size="10.8" font-weight="600" letter-spacing="1.2" fill="{TEXT_LABEL}">CONTRIBUTION ACTIVITY</text>
  <text x="{w - pad_x:.0f}" y="35" text-anchor="end" font-family='{FONT_MONO}' font-size="10.6" font-weight="500" fill="{ACCENT}">{esc(right_header)}</text>

  <!-- Subtle Horizontal Reference Gridlines -->
  <line x1="{px_l:.1f}" y1="{py_t:.1f}" x2="{px_r:.1f}" y2="{py_t:.1f}" stroke="rgba(255,255,255,0.065)" stroke-width="1" stroke-dasharray="3 5"/>
  <line x1="{px_l:.1f}" y1="{mid_y:.1f}" x2="{px_r:.1f}" y2="{mid_y:.1f}" stroke="rgba(255,255,255,0.065)" stroke-width="1" stroke-dasharray="3 5"/>
  <line x1="{px_l:.1f}" y1="{py_b:.1f}" x2="{px_r:.1f}" y2="{py_b:.1f}" stroke="{DIVIDER}" stroke-width="1"/>
  {y_axis_svg}

  <!-- Gradient Area Fill + Soft Optical Bloom + Crisp Monotone Spline -->
  <path class="area" d="{area_d}" fill="url(#{uid}-area)"/>
  <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="url(#{uid}-line)" stroke-width="6" opacity="0.32" filter="url(#{uid}-bloom)" stroke-linecap="round"/>
  <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="url(#{uid}-line)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Peak Drop-Line, Glowing Node & Frosted Callout Pill -->
  <g class="peak-ui">
    <line x1="{peak_x:.2f}" y1="{peak_y + 5:.2f}" x2="{peak_x:.2f}" y2="{py_b:.1f}" stroke="{ACCENT}" stroke-opacity="0.28" stroke-width="1" stroke-dasharray="2 3"/>
    <line x1="{peak_x:.2f}" y1="{pill_y + 20:.1f}" x2="{peak_x:.2f}" y2="{peak_y - 5:.2f}" stroke="{ACCENT}" stroke-opacity="0.50" stroke-width="1"/>
    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="20" rx="10" fill="rgba(16,22,33,0.88)" stroke="rgba(94,234,212,0.45)" stroke-width="1"/>
    <text x="{pill_x + pill_w / 2:.1f}" y="{pill_y + 13.2:.1f}" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.8" font-weight="600" fill="{ACCENT}">{esc(peak_pill_txt)}</text>
  </g>
  <circle class="peak-ring" cx="{peak_x:.2f}" cy="{peak_y:.2f}" r="4.5" fill="{ACCENT}"/>
  <circle cx="{peak_x:.2f}" cy="{peak_y:.2f}" r="4.0" fill="#0F141E" stroke="{ACCENT}" stroke-width="2.4"/>

  <!-- Month Anchors & Bottom Real Summary Strip -->
  {month_svg}
  {stats_svg}
</svg>
"""


# ---------------------------------------------------------------------------
# 5. Distinct Color-Coded Languages Glass Card
# ---------------------------------------------------------------------------
def lang_color(name: str, idx: int) -> str:
    return LANG_COLORS.get(name, FALLBACK_LANG_PALETTE[idx % len(FALLBACK_LANG_PALETTE)])


def render_languages(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str | None:
    langs = data["languages"]
    if not langs:
        return None
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:6]
    total = sum(v for _, v in top)
    if total <= 0:
        return None

    uid = "lng-m" if mobile else "lng-d"
    basis = data["lang_basis"]
    if mobile:
        w, h, rx = 480, 98 + len(top) * 32, 20
        bar_x, bar_y, bar_w, bar_h = 24.0, 56.0, 432.0, 12.0
    else:
        rows_n = (len(top) + 1) // 2
        w, h, rx = 880, 96 + rows_n * 42, 22
        bar_x, bar_y, bar_w, bar_h = 28.0, 56.0, 824.0, 12.0

    font_css = embedder.css(f"LANGUAGES {basis} " + " ".join(n for n, _ in top))

    cur_x = bar_x
    segs = []
    gap = 2.5
    for i, (name, size) in enumerate(top):
        sw = (size / total) * bar_w
        col = lang_color(name, i)
        draw_w = max(sw - (gap if i < len(top) - 1 else 0), 3.0)
        segs.append(f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{draw_w:.2f}" height="{bar_h}" fill="{col}"/>')
        cur_x += sw

    rows_svg = []
    if mobile:
        for i, (name, size) in enumerate(top):
            pct = (size / total) * 100.0
            ry = 98 + i * 32
            col = lang_color(name, i)
            fw = max(6.0, (pct / 100.0) * bar_w)
            rows_svg.append(
                f'<circle cx="29" cy="{ry - 4}" r="4.2" fill="{col}"/>'
                f'<text x="42" y="{ry}" font-family=\'{FONT_SANS}\' font-size="13" font-weight="600" fill="{TEXT_MAIN}">{esc(name)}</text>'
                f'<text x="456" y="{ry}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="11.5" font-weight="600" fill="{col}">{pct:.1f}%</text>'
                f'<rect x="24" y="{ry + 8}" width="{bar_w:.0f}" height="4.5" rx="2.25" fill="{TRACK}"/>'
                f'<rect class="bar-fill" x="24" y="{ry + 8}" width="{fw:.1f}" height="4.5" rx="2.25" fill="{col}"/>'
            )
    else:
        col_w = 394.0
        for i, (name, size) in enumerate(top):
            pct = (size / total) * 100.0
            c_idx = i % 2
            r_idx = i // 2
            ix = 28.0 + c_idx * 430.0
            ry = 102 + r_idx * 42
            col = lang_color(name, i)
            fw = max(8.0, (pct / 100.0) * col_w)
            rows_svg.append(
                f'<circle cx="{ix + 5:.0f}" cy="{ry - 4.5}" r="4.2" fill="{col}"/>'
                f'<text x="{ix + 18:.0f}" y="{ry}" font-family=\'{FONT_SANS}\' font-size="13.2" font-weight="600" fill="{TEXT_MAIN}">{esc(name)}</text>'
                f'<text x="{ix + col_w:.0f}" y="{ry}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="11.8" font-weight="600" fill="{col}">{pct:.1f}%</text>'
                f'<rect x="{ix:.0f}" y="{ry + 9}" width="{col_w:.0f}" height="5" rx="2.5" fill="{TRACK}"/>'
                f'<rect class="bar-fill" x="{ix:.0f}" y="{ry + 9}" width="{fw:.1f}" height="5" rx="2.5" fill="{col}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Repository Language Breakdown">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/></clipPath>
    <clipPath id="{uid}-bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>
    {glass_defs(uid, glow_hex=ACCENT_ALT, glow_op=0.11)}
  </defs>
  <style>
    {font_css}
    .bar-fill {{
      transform-box: fill-box;
      transform-origin: left center;
      animation: barUnfurl 1.0s cubic-bezier(0.16, 1, 0.3, 1) 0.16s backwards;
    }}
    @keyframes barUnfurl {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    @media (prefers-reduced-motion: reduce) {{ .bar-fill {{ animation: none; transform: none; }} }}
  </style>
  {glass_panel(uid, w, h, rx, glow1=(110, h - 14, 210, 100))}
  <text x="{bar_x:.0f}" y="35" font-family='{FONT_MONO}' font-size="10.8" font-weight="600" letter-spacing="1.2" fill="{TEXT_LABEL}">LANGUAGES</text>
  <text x="{w - bar_x:.0f}" y="35" text-anchor="end" font-family='{FONT_MONO}' font-size="10.2" fill="{TEXT_LABEL}">{esc(basis)}</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{TRACK}"/>
  <g clip-path="url(#{uid}-bar)"><g class="bar-fill">{''.join(segs)}</g></g>
  {''.join(rows_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 6. Core Stack (Nested Frosted Glass + Platinum #C9CDD3 Icons) & Footer
# ---------------------------------------------------------------------------
def render_stack(embedder: FontEmbedder, mobile: bool = False) -> str:
    uid = "stk-m" if mobile else "stk-d"
    corpus = (
        "01 LANGUAGES 02 AI & ML 03 WEB & TOOLS "
        "Python C Java JavaScript TypeScript SQL Core programming & DSA "
        "YOLOv8 ONNX OpenCV NumPy Pandas Scikit-learn Models data & analysis "
        "FastAPI HTML5 CSS3 Git & GitHub Linux Figma Backend web & workflow"
    )
    font_css = embedder.css(corpus)
    if mobile:
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="332" viewBox="0 0 480 332" role="img" aria-label="Core Technology Stack">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="479" height="331" rx="20"/></clipPath>
    {glass_defs(uid, glow_hex=PLATINUM, glow_op=0.07)}
  </defs>
  <style>
    {font_css}
    .in {{ opacity: 0; animation: sIn 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    @keyframes sIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} }}
  </style>
  {glass_panel(uid, 480, 332, 20, glow1=(240, 20, 220, 90))}
  <g class="in" style="animation-delay:0.08s">
    <rect x="16" y="16" width="448" height="92" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <text x="34" y="44" font-family='{FONT_MONO}' font-size="11" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">01 / LANGUAGES</text>
    <text x="34" y="76" font-family='{FONT_SANS}' font-size="14.5" font-weight="500" fill="{TEXT_MAIN}">Python · C · Java · JavaScript · TypeScript · SQL</text>
  </g>
  <g class="in" style="animation-delay:0.16s">
    <rect x="16" y="120" width="448" height="92" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <text x="34" y="148" font-family='{FONT_MONO}' font-size="11" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">02 / AI &amp; ML</text>
    <text x="34" y="180" font-family='{FONT_SANS}' font-size="14.5" font-weight="500" fill="{TEXT_MAIN}">YOLOv8 · ONNX · OpenCV · NumPy · Pandas · Scikit-learn</text>
  </g>
  <g class="in" style="animation-delay:0.24s">
    <rect x="16" y="224" width="448" height="92" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <text x="34" y="252" font-family='{FONT_MONO}' font-size="11" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">03 / WEB &amp; TOOLS</text>
    <text x="34" y="284" font-family='{FONT_SANS}' font-size="14.5" font-weight="500" fill="{TEXT_MAIN}">FastAPI · HTML5 · CSS3 · Git · Linux · Figma</text>
  </g>
</svg>
"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="176" viewBox="0 0 880 176" role="img" aria-label="Core Technology Stack">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="879" height="175" rx="22"/></clipPath>
    {glass_defs(uid, glow_hex=PLATINUM, glow_op=0.07)}
  </defs>
  <style>
    {font_css}
    .in {{ opacity: 0; animation: sIn 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    @keyframes sIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} }}
  </style>
  {glass_panel(uid, 880, 176, 22, glow1=(440, 16, 320, 90))}
  <g class="in" style="animation-delay:0.10s">
    <rect x="18" y="18" width="272" height="140" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <g fill="none" stroke="{PLATINUM}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
      <polyline points="40,39 36,43 40,47"/><polyline points="46,39 50,43 46,47"/><line x1="44" y1="38" x2="42" y2="48"/>
    </g>
    <text x="60" y="46.5" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">01 / LANGUAGES</text>
    <text x="36" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_MAIN}">Python · C · Java</text>
    <text x="36" y="110" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_SEC}">JavaScript · TypeScript · SQL</text>
    <text x="36" y="138" font-family='{FONT_MONO}' font-size="10.2" fill="{TEXT_LABEL}">Core programming &amp; DSA</text>
  </g>
  <g class="in" style="animation-delay:0.18s">
    <rect x="304" y="18" width="272" height="140" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <g fill="none" stroke="{PLATINUM}" stroke-width="1.5">
      <circle cx="325" cy="40" r="2"/><circle cx="325" cy="47" r="2"/><circle cx="335" cy="43.5" r="2.2"/>
      <line x1="327" y1="40.5" x2="333" y2="43"/><line x1="327" y1="46.5" x2="333" y2="44"/>
    </g>
    <text x="346" y="46.5" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">02 / AI &amp; ML</text>
    <text x="322" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_MAIN}">YOLOv8 · ONNX · OpenCV</text>
    <text x="322" y="110" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_SEC}">NumPy · Pandas · Scikit-learn</text>
    <text x="322" y="138" font-family='{FONT_MONO}' font-size="10.2" fill="{TEXT_LABEL}">Models, data &amp; analysis</text>
  </g>
  <g class="in" style="animation-delay:0.26s">
    <rect x="590" y="18" width="272" height="140" rx="14" fill="rgba(255,255,255,0.038)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <g fill="none" stroke="{PLATINUM}" stroke-width="1.5" stroke-linejoin="round">
      <polygon points="615,37 622,41 615,45 608,41"/><polyline points="608,45 615,49 622,45"/>
    </g>
    <text x="632" y="46.5" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{TEXT_LABEL}">03 / WEB &amp; TOOLS</text>
    <text x="608" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_MAIN}">FastAPI · HTML5 · CSS3</text>
    <text x="608" y="110" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{TEXT_SEC}">Git &amp; GitHub · Linux · Figma</text>
    <text x="608" y="138" font-family='{FONT_MONO}' font-size="10.2" fill="{TEXT_LABEL}">Backend, web &amp; workflow</text>
  </g>
</svg>
"""


def render_footer(embedder: FontEmbedder) -> str:
    uid = "ftr"
    font_css = embedder.css("Kazi Mustafijur Rahaman Kolkata, India · B.Tech CSE (AI/ML)")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="56" viewBox="0 0 880 56" role="img" aria-label="Kazi Mustafijur Rahaman — Kolkata, India">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="879" height="55" rx="16"/></clipPath>
    {glass_defs(uid, glow_hex=ACCENT, glow_op=0.09)}
  </defs>
  <style>{font_css}</style>
  {glass_panel(uid, 880, 56, 16, glow1=(440, 28, 280, 48))}
  <text x="26" y="32.5" font-family='{FONT_SANS}' font-size="13.2" font-weight="500" fill="{TEXT_MAIN}">Kazi Mustafijur Rahaman</text>
  <text x="854" y="32.5" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{TEXT_LABEL}">Kolkata, India · B.Tech CSE (AI/ML)</text>
</svg>
"""


# ---------------------------------------------------------------------------
# Sync README Telemetry Block (Shows ONLY Live Fetched Charts)
# ---------------------------------------------------------------------------
def sync_readme_telemetry(has_contrib: bool, has_languages: bool) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    blocks: list[str] = []
    if has_contrib or has_languages:
        blocks.append("\n<br />\n\n### Contributions &amp; Languages\n")
    if has_contrib:
        blocks.append(
            '<div align="center">\n'
            '  <picture>\n'
            '    <source media="(max-width: 600px)" srcset="./assets/contributions-mobile.svg" />\n'
            '    <img alt="52-Week GitHub Contribution Activity Graph" src="./assets/contributions.svg" width="100%" />\n'
            '  </picture>\n'
            '</div>\n'
        )
    if has_languages:
        if has_contrib:
            blocks.append("\n<br />\n")
        blocks.append(
            '<div align="center">\n'
            '  <picture>\n'
            '    <source media="(max-width: 600px)" srcset="./assets/languages-mobile.svg" />\n'
            '    <img alt="Repository Language Breakdown" src="./assets/languages.svg" width="100%" />\n'
            '  </picture>\n'
            '</div>\n'
        )

    inner = "\n".join(blocks).strip()
    replacement = (
        f"<!-- TELEMETRY:START -->\n{inner}\n<!-- TELEMETRY:END -->"
        if inner
        else "<!-- TELEMETRY:START -->\n<!-- TELEMETRY:END -->"
    )
    updated = re.sub(
        r"<!-- TELEMETRY:START -->[\s\S]*?<!-- TELEMETRY:END -->",
        replacement,
        content,
        count=1,
    )
    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    embedder = FontEmbedder()
    data = fetch_github_data()

    (OUTPUT_DIR / "hero.svg").write_text(render_hero(data, embedder, mobile=False), encoding="utf-8")
    (OUTPUT_DIR / "hero-mobile.svg").write_text(render_hero(data, embedder, mobile=True), encoding="utf-8")
    (OUTPUT_DIR / "stack.svg").write_text(render_stack(embedder, mobile=False), encoding="utf-8")
    (OUTPUT_DIR / "stack-mobile.svg").write_text(render_stack(embedder, mobile=True), encoding="utf-8")
    (OUTPUT_DIR / "footer.svg").write_text(render_footer(embedder), encoding="utf-8")

    for idx, (slug, label, kind) in enumerate(CONTACTS):
        (OUTPUT_DIR / f"{slug}.svg").write_text(render_contact(slug, label, kind, idx, embedder), encoding="utf-8")

    for idx, proj in enumerate(PROJECTS):
        stars = data["repo_stars"].get(proj["repo"].lower())
        (OUTPUT_DIR / f"{proj['slug']}.svg").write_text(render_project(proj, stars, idx, embedder), encoding="utf-8")

    con_d = render_contributions(data, embedder, mobile=False)
    con_m = render_contributions(data, embedder, mobile=True)
    has_contrib = bool(con_d and con_m)
    if has_contrib:
        (OUTPUT_DIR / "contributions.svg").write_text(con_d, encoding="utf-8")
        (OUTPUT_DIR / "contributions-mobile.svg").write_text(con_m, encoding="utf-8")

    lng_d = render_languages(data, embedder, mobile=False)
    lng_m = render_languages(data, embedder, mobile=True)
    has_languages = bool(lng_d and lng_m)
    if has_languages:
        (OUTPUT_DIR / "languages.svg").write_text(lng_d, encoding="utf-8")
        (OUTPUT_DIR / "languages-mobile.svg").write_text(lng_m, encoding="utf-8")

    sync_readme_telemetry(has_contrib=has_contrib, has_languages=has_languages)
    total_c = data["contributions"]["total"] if data["contributions"] else None
    exact_c = data["contributions"]["has_exact_counts"] if data["contributions"] else False
    print(f"[ok] Built glass SVGs (contributions={total_c}, exact_weekly={exact_c}, languages={has_languages}, embedded_fonts={bool(embedder.raw_fonts)})")


if __name__ == "__main__":
    main()