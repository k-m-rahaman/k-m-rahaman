#!/usr/bin/env python3
"""
Editorial Warm Parchment & Forest Green Book Profile Generator (v5) for k-m-rahaman.
- Smooth 60fps 16s open/read/close hardcover book hero with continuous S-curve turn,
  dynamic cast shading, reactive silk ribbon, and floating GitHub emblem
- Open two-page book spread for live GitHub Contributions (animated spline) & Languages
- 5 Editorial Bookplate Trophy Seals (S / A+ / A / B+ ranks) computed from live GitHub metrics
- Zero invented numbers, hides stars < 5 on project cards, and writes no timestamps
"""

from __future__ import annotations

import base64
import html
import io
import math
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
# Editorial Palette & Verified Profile Configuration
# ---------------------------------------------------------------------------
USERNAME = os.getenv("GITHUB_USERNAME", "k-m-rahaman")
GITHUB_TOKEN = os.getenv("PROFILE_TOKEN") or os.getenv("GITHUB_TOKEN") or ""
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "assets"
README_PATH = ROOT_DIR / "README.md"
FONT_CACHE_DIR = ROOT_DIR / "scripts" / ".font-cache"

# Warm Cream, Crisp Paper, Deep Forest Green & Champagne Gold Foil System
CANVAS = "#F5F2EB"
PAPER = "#FCFBF8"
PAPER_ALT = "#F8F5EE"
SAND_TINT = "#EFE8DB"
BORDER = "#E4DDD0"
BORDER_SOFT = "#ECE6DA"
INK_MAIN = "#1E2521"
INK_SEC = "#5A625C"
INK_MUTED = "#848B84"
FOREST = "#244E3D"
FOREST_DARK = "#173529"
FOREST_LIGHT = "#3B7A62"
FOREST_SOFT = "#DDEBE4"
GOLD_FOIL = "#DFC99B"
WARM_GOLD = "#C79A63"
RIBBON = "#9B3D37"
TRACK = "#EAE4D8"

# Official 24x24 GitHub Octocat vector path
GITHUB_MARK_PATH = (
    "M12 0.297C5.37 0.297 0 5.67 0 12.297c0 5.303 3.438 9.8 8.205 11.385"
    ".6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61"
    "C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236"
    " 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93"
    " 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23"
    ".96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23"
    ".645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92"
    ".42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57"
    "C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"
)

# Distinct, high-contrast editorial ink colors for Languages on warm paper
LANG_COLORS = {
    "Python": "#244E3D",           # Deep Forest Green
    "JavaScript": "#C58926",       # Warm Ochre Gold
    "TypeScript": "#2B5B84",       # Editorial Slate Blue
    "Java": "#A63E42",             # Muted Burgundy
    "C": "#5B636E",                # Charcoal Slate
    "HTML": "#C4633E",             # Warm Terracotta
    "CSS": "#6E4F8A",              # Dusty Plum
    "C++": "#9A4C6E",              # Berry Ink
    "Jupyter Notebook": "#B86B2B", # Copper
    "Shell": "#3E7A5B",            # Sage Green
    "PowerShell": "#2E7478",       # Deep Petrol Teal
    "SQL": "#3A6B88",              # Cerulean Ink
}
FALLBACK_LANG_PALETTE = ["#244E3D", "#C58926", "#2B5B84", "#A63E42", "#C4633E", "#6E4F8A"]

# Enamel & ribbon palettes for the 5 Bookplate Trophy Seals
SEAL_STYLES = {
    "forest": ("#244E3D", "#173529", "#3B7A62", "#9B3D37"),
    "moss": ("#2F5E48", "#1E4232", "#4E9272", "#244E3D"),
    "slate": ("#264B73", "#183350", "#4A7EB3", "#264B73"),
    "terracotta": ("#8A4A2B", "#63321B", "#C47A4E", "#8A4A2B"),
    "ochre": ("#7A5B24", "#553E16", "#C79A63", "#7A5B24"),
}

FONT_SOURCES = {
    "serif": (
        "Lora-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora%5Bwght%5D.ttf",
    ),
    "serif_it": (
        "Lora-Italic-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora-Italic%5Bwght%5D.ttf",
    ),
    "sans": (
        "Inter-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
    ),
    "mono": (
        "JetBrainsMono-Variable.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    ),
}

FONT_SERIF = '"LoraVar", Georgia, "Times New Roman", serif'
FONT_SANS = '"InterVar", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
FONT_MONO = '"JetBrainsVar", "SF Mono", ui-monospace, Menlo, Consolas, monospace'

CONTACTS = [
    ("contact-repositories", "Repositories", "repo"),
    ("contact-linkedin", "LinkedIn", "linkedin"),
    ("contact-email", "Email", "mail"),
]

# Icon-free editorial folio project cards with verified live repository slugs
PROJECTS = [
    {
        "slug": "project-ocula",
        "repo": "CodeAlpha_ObjectDetectionTracking",
        "index": "01 / OBJECT DETECTION",
        "title": "Ocula",
        "line1": "Multi-object detection and tracking across",
        "line2": "video built with YOLOv8n and ByteTrack.",
        "stack": "Python · YOLOv8n · ByteTrack",
        "title_color": "#1F513F",  # Deep Forest
        "glow": "#4C8C74",
    },
    {
        "slug": "project-verba",
        "repo": "CodeAlpha_LanguageTranslationTool",
        "index": "02 / TRANSLATION STUDIO",
        "title": "Verba",
        "line1": "Multilingual translation tool with document",
        "line2": "support, history, and a clean workspace UI.",
        "stack": "JavaScript · Python · FastAPI",
        "title_color": "#264B73",  # Editorial Slate Blue
        "glow": "#5B87B5",
    },
    {
        "slug": "project-ecolens",
        "repo": "Ecolens",
        "index": "03 / CAMPUS SUSTAINABILITY",
        "title": "EcoLens",
        "line1": "AI-assisted waste sorting web app with fast",
        "line2": "image checks and multilingual guidance.",
        "stack": "JavaScript · ONNX · YOLOv8-Nano",
        "title_color": "#375F3B",  # Moss Olive
        "glow": "#6B9C6F",
    },
    {
        "slug": "project-dronemap",
        "repo": "DroneMap_AI_2.0",
        "index": "04 / MAPPING PROTOTYPE",
        "title": "DroneMap AI",
        "line1": "Aerial imagery prototype for detecting building",
        "line2": "footprints and exporting survey features.",
        "stack": "Python · ML · Mapping",
        "title_color": "#874E2B",  # Warm Terracotta Bronze
        "glow": "#C98D5B",
    },
]

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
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
# Font Subsetting & Base64 WOFF2 Embedding (Lora + Inter + JetBrains Mono)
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
        chars = "".join(sorted(set(corpus + "0123456789.,k%★↗·/:-+—@&()✓*IVXSAB ")))
        specs = (
            ("serif", "LoraVar", "normal"),
            ("serif_it", "LoraVar", "italic"),
            ("sans", "InterVar", "normal"),
            ("mono", "JetBrainsVar", "normal"),
        )
        blocks = []
        for key, family, style in specs:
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
                        f"@font-face{{font-family:'{family}';font-style:{style};font-weight:100 900;"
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
    try:
        resp = requests.get(
            f"https://github.com/users/{USERNAME}/contributions",
            headers={**headers, "Accept": "text/html"},
            timeout=20,
        )
        if not resp.ok:
            return None
        html_text = resp.text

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
        "followers": None,
        "total_stars": None,
        "contributions": None,
        "languages": None,
        "lang_basis": "By repository",
        "repo_stars": {},
    }
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "k-m-rahaman-editorial-book-profile",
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
                data["followers"] = user["followers"]["totalCount"]
                data["repo_stars"] = {r["name"].lower(): r["stargazerCount"] for r in repos}
                data["total_stars"] = sum(r["stargazerCount"] for r in repos)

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
        if u_resp.ok:
            uj = u_resp.json()
            if isinstance(uj.get("public_repos"), int):
                data["public_repos"] = uj["public_repos"]
            if isinstance(uj.get("followers"), int):
                data["followers"] = uj["followers"]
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
            star_sum = 0
            for r in repos:
                st = r.get("stargazers_count", 0)
                star_sum += st
                data["repo_stars"][r["name"].lower()] = st
                if r["name"].lower() == USERNAME.lower():
                    continue
                lang = r.get("language")
                if lang:
                    lang_repo_counts[lang] = lang_repo_counts.get(lang, 0) + 1
            data["total_stars"] = star_sum
            if lang_repo_counts:
                data["languages"] = lang_repo_counts
                data["lang_basis"] = f"{sum(lang_repo_counts.values())} repositories"
    except Exception:
        pass

    data["contributions"] = fetch_public_contributions(headers)
    return data


# ---------------------------------------------------------------------------
# Helpers, Geometry & Rank Calculation
# ---------------------------------------------------------------------------
def esc(v: Any) -> str:
    return html.escape(str(v), quote=True)


def compute_rank(value: float, thresholds: list[tuple[float, str]]) -> tuple[str, int]:
    grade = "B"
    for cutoff, label in thresholds:
        if value >= cutoff:
            grade = label
    top_cut = thresholds[-1][0]
    pct = min(98, max(24, int(round((value / top_cut) * 100))))
    return grade, pct


def scalloped_seal_pts(cx: float, cy: float, r_out: float, r_in: float, lobes: int = 16) -> str:
    pts = []
    for k in range(lobes * 2):
        r = r_out if k % 2 == 0 else r_in
        ang = math.radians(-90.0 + k * (180.0 / lobes))
        pts.append(f"{cx + r * math.cos(ang):.2f},{cy + r * math.sin(ang):.2f}")
    return " ".join(pts)


def build_monotone_path(points: list[tuple[float, float]]) -> str:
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
        tangents[i] = 0.0 if slopes[i - 1] * slopes[i] <= 0 else (slopes[i - 1] + slopes[i]) * 0.5

    for i in range(n - 1):
        if slopes[i] == 0.0:
            tangents[i] = tangents[i + 1] = 0.0
        else:
            a, b = tangents[i] / slopes[i], tangents[i + 1] / slopes[i]
            sq = a * a + b * b
            if sq > 9.0:
                tau = 3.0 / (sq ** 0.5)
                tangents[i] = tau * a * slopes[i]
                tangents[i + 1] = tau * b * slopes[i]

    cmds = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(n - 1):
        h = dx[i] / 3.0
        c1x, c1y = points[i][0] + h, points[i][1] + tangents[i] * h
        c2x, c2y = points[i + 1][0] - h, points[i + 1][1] - tangents[i + 1] * h
        cmds.append(f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {points[i + 1][0]:.2f} {points[i + 1][1]:.2f}")
    return " ".join(cmds)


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


def lang_color(name: str, idx: int) -> str:
    return LANG_COLORS.get(name, FALLBACK_LANG_PALETTE[idx % len(FALLBACK_LANG_PALETTE)])


def editorial_shadow_defs(uid: str) -> str:
    return f"""
    <filter id="{uid}-shadow" x="-12%" y="-12%" width="124%" height="134%">
      <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#2B261E" flood-opacity="0.12"/>
    </filter>
    <filter id="{uid}-float-shadow" x="-20%" y="-20%" width="140%" height="150%">
      <feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#2B261E" flood-opacity="0.11"/>
    </filter>
    <filter id="{uid}-desk-blur" x="-15%" y="-80%" width="130%" height="260%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
    <filter id="{uid}-linen" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="saturate" values="0" in="n"/>
    </filter>
    <radialGradient id="{uid}-glow-green" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#3B7A62" stop-opacity="0.18"/>
      <stop offset="60%" stop-color="#3B7A62" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="#3B7A62" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-glow-sand" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#D4A66A" stop-opacity="0.20"/>
      <stop offset="60%" stop-color="#D4A66A" stop-opacity="0.055"/>
      <stop offset="100%" stop-color="#D4A66A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-spine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2B261E" stop-opacity="0"/>
      <stop offset="44%" stop-color="#2B261E" stop-opacity="0.09"/>
      <stop offset="50%" stop-color="#2B261E" stop-opacity="0.15"/>
      <stop offset="56%" stop-color="#2B261E" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#2B261E" stop-opacity="0"/>
    </linearGradient>
    """


def cover_corner_brackets(x: float, y: float, w: float, h: float, arm: float = 12.0, col: str = GOLD_FOIL) -> str:
    x2, y2 = x + w, y + h
    return (
        f'<g fill="none" stroke="{col}" stroke-width="1.3" stroke-opacity="0.78" stroke-linecap="square">'
        f'<path d="M {x} {y + arm} V {y} H {x + arm}"/>'
        f'<path d="M {x2 - arm} {y} H {x2} V {y + arm}"/>'
        f'<path d="M {x} {y2 - arm} V {y2} H {x + arm}"/>'
        f'<path d="M {x2 - arm} {y2} H {x2} V {y2 - arm}"/>'
        f'</g>'
    )


def floating_github_badge(uid: str, x: float, y: float, size: float = 38.0) -> str:
    """Floating editorial paper medallion holding the crisp forest-green GitHub mark."""
    scale = (size * 0.54) / 24.0
    ix = x + (size - 24.0 * scale) / 2.0
    iy = y + (size - 24.0 * scale) / 2.0
    rx = round(size * 0.32, 1)
    return (
        f'<g class="gh-float">'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{rx}" '
        f'fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-float-shadow)"/>'
        f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{size - 2:.1f}" height="{size - 2:.1f}" rx="{rx - 1}" '
        f'fill="none" stroke="#FFFFFF" stroke-opacity="0.88" stroke-width="1"/>'
        f'<g transform="translate({ix:.2f} {iy:.2f}) scale({scale:.4f})">'
        f'<path d="{GITHUB_MARK_PATH}" fill="{FOREST}"/>'
        f'</g>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 1. Silky 60fps Hardcover Book Hero (16s Open / Read / Close, Zero Jitter)
# ---------------------------------------------------------------------------
def render_hero(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str:
    contrib = data["contributions"]
    total_c = f"{contrib['total']:,}" if (contrib and contrib.get("total") is not None) else None
    repos_s = f"{data['public_repos']} public" if data["public_repos"] is not None else None
    streak_s = (
        f"{contrib['current_streak']}d · Best {contrib['longest_streak']}d"
        if (contrib and contrib.get("current_streak", 0) > 0)
        else (f"Best {contrib['longest_streak']}d" if (contrib and contrib.get("longest_streak", 0) > 0) else None)
    )

    folio_rows: list[tuple[str, str]] = [
        ("Degree", "B.Tech CSE (AI / ML)"),
        ("Experience", "AI Intern · CodeAlpha"),
    ]
    if repos_s:
        folio_rows.append(("Repositories", repos_s))
    if total_c:
        folio_rows.append(("Contributions (1Y)", total_c))
    if streak_s:
        folio_rows.append(("Streak", streak_s))

    corpus = (
        "PROFILE FOLIO PREPARED ENGINEERING EDITION VOL. I Kazi Mustafijur Rahaman "
        "Aspiring AI Engineer Exploring Machine Learning Problem Solving Full Stack Development "
        "Everything in steady motion. Kolkata India @k-m-rahaman OPEN SOURCE EDITION "
        "K·M·R GITHUB PORTFOLIO Consistently building and learning. "
        + " ".join(f"{k} {v}" for k, v in folio_rows)
    )
    font_css = embedder.css(corpus)

    # Mobile 480x394 — Smooth Single-Arc Cover Swing + Floating GitHub Medallion
    if mobile:
        uid = "hero-m"
        w, h = 480, 394
        rows_svg = []
        for i, (k, v) in enumerate(folio_rows[:4]):
            ry = 234 + i * 28
            rows_svg.append(
                f'<line x1="42" y1="{ry - 16}" x2="438" y2="{ry - 16}" stroke="{BORDER_SOFT}" stroke-width="1"/>'
                f'<text x="42" y="{ry}" font-family=\'{FONT_SANS}\' font-size="11.5" fill="{INK_MUTED}">{esc(k)}</text>'
                f'<text x="438" y="{ry}" text-anchor="end" font-family=\'{FONT_SANS}\' font-size="12" font-weight="600" fill="{INK_MAIN}">{esc(v)}</text>'
            )

        bands_m = "".join(
            f'<rect x="24" y="{by}" width="18" height="3.5" rx="1" fill="#0F261D" opacity="0.55"/>'
            f'<line x1="25" y1="{by}" x2="41" y2="{by}" stroke="{GOLD_FOIL}" stroke-opacity="0.45" stroke-width="0.8"/>'
            for by in (84, 144, 244, 304)
        )

        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Kazi Mustafijur Rahaman — Opening Editorial Profile">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="24"/></clipPath>
    <clipPath id="{uid}-cov-clip"><rect x="24" y="32" width="432" height="324" rx="16"/></clipPath>
    <clipPath id="{uid}-pg-clip"><rect x="24" y="32" width="432" height="324" rx="16"/></clipPath>
    {editorial_shadow_defs(uid)}
    <linearGradient id="{uid}-cover" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#295945"/>
      <stop offset="52%" stop-color="{FOREST}"/>
      <stop offset="100%" stop-color="{FOREST_DARK}"/>
    </linearGradient>
    <linearGradient id="{uid}-cast" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1E1A14" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#1E1A14" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#1E1A14" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-foil-sheen" x1="0%" y1="0%" x2="100%" y2="100%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="44%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF7E2" stop-opacity="0.22"/>
      <stop offset="56%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="100%" stop-color="#FFF7E2" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate"
                        values="-1.3 0;1.5 0;1.5 0" keyTimes="0;0.24;1" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .float-sheet {{ animation: gentleFloat 6.2s ease-in-out infinite alternate; }}
    .gh-float {{ animation: ghBob 5.0s ease-in-out infinite alternate; }}
    .cover-loop {{ transform-origin: 24px 194px; animation: mobileCover 16s linear infinite; }}
    .cover-light {{ animation: covLight 16s linear infinite; }}
    .cast-loop {{ transform-origin: 24px 194px; animation: mobileCast 16s linear infinite; }}
    .orb-a {{ animation: orbDrift 11s ease-in-out infinite alternate; }}
    .ribbon-sway {{ transform-box: fill-box; transform-origin: top center; animation: ribSway 5.4s ease-in-out infinite alternate; }}

    @keyframes mobileCover {{
      0%, 12% {{ transform: scaleX(1) skewY(0deg); opacity: 1; animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      21% {{ transform: scaleX(0) skewY(-2.4deg); opacity: 1; }}
      21.01%, 81.99% {{ transform: scaleX(0) skewY(-2.4deg); opacity: 0; }}
      82% {{ transform: scaleX(0) skewY(-2.4deg); opacity: 1; animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); }}
      91%, 100% {{ transform: scaleX(1) skewY(0deg); opacity: 1; }}
    }}
    @keyframes covLight {{
      0%, 12% {{ opacity: 0; animation-timing-function: ease-in-out; }}
      17% {{ opacity: 0.20; animation-timing-function: ease-in-out; }}
      21%, 82% {{ opacity: 0; animation-timing-function: ease-in-out; }}
      86.5% {{ opacity: 0.18; animation-timing-function: ease-in-out; }}
      91%, 100% {{ opacity: 0; }}
    }}
    @keyframes mobileCast {{
      0%, 12% {{ transform: scaleX(1); opacity: 0.34; animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      22% {{ transform: scaleX(0.02); opacity: 0; }}
      81% {{ transform: scaleX(0.02); opacity: 0; animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      91%, 100% {{ transform: scaleX(1); opacity: 0.34; }}
    }}
    @keyframes gentleFloat {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-4px); }} }}
    @keyframes ghBob {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-5px); }} }}
    @keyframes orbDrift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(18px, -12px); }} }}
    @keyframes ribSway {{ from {{ transform: rotate(-2.2deg); }} to {{ transform: rotate(2.2deg); }} }}

    @media (prefers-reduced-motion: reduce) {{
      .float-sheet, .gh-float, .orb-a, .ribbon-sway {{ animation: none; }}
      .cover-loop, .cast-loop {{ display: none; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="24" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse class="orb-a" cx="410" cy="56" rx="185" ry="125" fill="url(#{uid}-glow-green)"/>
    <ellipse cx="75" cy="348" rx="175" ry="115" fill="url(#{uid}-glow-sand)"/>
  </g>

  <g class="float-sheet">
    <g class="ribbon-sway">
      <path d="M 42 352 H 54 V 378 L 48 370 L 42 378 Z" fill="{RIBBON}"/>
    </g>

    <rect x="28" y="38" width="428" height="324" rx="16" fill="{PAPER_ALT}" stroke="{BORDER}" stroke-width="1"/>
    <rect x="24" y="32" width="432" height="324" rx="16" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>
    <rect x="24" y="32" width="10" height="324" rx="4" fill="{FOREST}" opacity="0.10"/>

    <circle cx="46" cy="60" r="3.2" fill="{FOREST}"/>
    <text x="58" y="63.5" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" letter-spacing="1.0" fill="{INK_MUTED}">PROFILE / @K-M-RAHAMAN</text>
    <text x="438" y="63.5" text-anchor="end" font-family='{FONT_MONO}' font-size="9.5" fill="{INK_MUTED}">KOLKATA, IN</text>

    <text x="42" y="112" font-family='{FONT_SERIF}' font-size="30" font-weight="600" letter-spacing="-0.6" fill="{INK_MAIN}">Kazi Mustafijur</text>
    <text x="42" y="146" font-family='{FONT_SERIF}' font-size="30" font-style="italic" font-weight="500" letter-spacing="-0.5" fill="{FOREST}">Rahaman</text>
    <text x="42" y="174" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">Aspiring AI Engineer — Machine Learning,</text>
    <text x="42" y="193" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">Problem Solving &amp; Full Stack Development.</text>

    {''.join(rows_svg)}
    <text x="42" y="340" font-family='{FONT_MONO}' font-size="9.2" font-weight="600" letter-spacing="0.8" fill="{FOREST}">✓ CONSISTENTLY BUILDING &amp; LEARNING</text>

    <g clip-path="url(#{uid}-pg-clip)">
      <rect class="cast-loop" x="24" y="32" width="432" height="324" fill="url(#{uid}-cast)"/>
    </g>

    <g class="cover-loop">
      <rect x="24" y="32" width="432" height="324" rx="16" fill="url(#{uid}-cover)"/>
      <g clip-path="url(#{uid}-cov-clip)">
        <rect x="24" y="32" width="432" height="324" filter="url(#{uid}-linen)" opacity="0.06"/>
        <rect x="24" y="32" width="20" height="324" fill="#10271E" opacity="0.45"/>
        <rect x="24" y="32" width="432" height="324" fill="url(#{uid}-foil-sheen)"/>
        <rect class="cover-light" x="24" y="32" width="432" height="324" fill="#FFF7E2"/>
      </g>
      <line x1="44" y1="32" x2="44" y2="356" stroke="#0F261D" stroke-width="1.5"/>
      <line x1="46" y1="32" x2="46" y2="356" stroke="{GOLD_FOIL}" stroke-opacity="0.28" stroke-width="1"/>
      {bands_m}
      <rect x="58" y="48" width="382" height="292" rx="6" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.42" stroke-width="1"/>
      <rect x="64" y="54" width="370" height="280" rx="4" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.20" stroke-width="0.9"/>
      {cover_corner_brackets(58, 48, 382, 292, arm=12)}

      <text x="249" y="84" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.6" font-weight="600" letter-spacing="2.0" fill="{GOLD_FOIL}" opacity="0.85">ENGINEERING FOLIO · VOL. I</text>
      <polygon points="249,102 269,122 249,142 229,122" fill="#F5F2EB" fill-opacity="0.06" stroke="{GOLD_FOIL}" stroke-opacity="0.65" stroke-width="1"/>
      <text x="249" y="126" text-anchor="middle" font-family='{FONT_SERIF}' font-size="11" font-weight="600" letter-spacing="0.8" fill="{GOLD_FOIL}">KMR</text>

      <text x="249" y="186" text-anchor="middle" font-family='{FONT_SERIF}' font-size="28" font-weight="600" letter-spacing="-0.4" fill="#FAF7F0">Kazi Mustafijur</text>
      <text x="249" y="220" text-anchor="middle" font-family='{FONT_SERIF}' font-size="28" font-style="italic" font-weight="500" fill="{GOLD_FOIL}">Rahaman</text>
      <text x="249" y="252" text-anchor="middle" font-family='{FONT_SANS}' font-size="11.5" fill="#C7D7CE">B.Tech CSE (AI / ML) · Aspiring AI Engineer</text>
      <line x1="168" y1="276" x2="330" y2="276" stroke="{GOLD_FOIL}" stroke-opacity="0.35" stroke-width="1"/>
      <text x="249" y="304" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.6" letter-spacing="1.8" fill="#A7C2B4">KOLKATA · OPEN SOURCE EDITION</text>
    </g>
  </g>

  {floating_github_badge(uid, x=424, y=10, size=34)}
</svg>
"""

    # Desktop 880x390 — Butter-Smooth 60fps 2-Half S-Curve Turn + Floating GitHub Medallion
    uid = "hero-d"
    w, h = 880, 390
    rows_svg = []
    for i, (k, v) in enumerate(folio_rows[:5]):
        ry = 172 + i * 28
        rows_svg.append(
            f'<line x1="472" y1="{ry - 17}" x2="778" y2="{ry - 17}" stroke="{BORDER_SOFT}" stroke-width="1"/>'
            f'<text x="472" y="{ry}" font-family=\'{FONT_SANS}\' font-size="11.5" fill="{INK_MUTED}">{esc(k)}</text>'
            f'<text x="778" y="{ry}" text-anchor="end" font-family=\'{FONT_SANS}\' font-size="12" font-weight="600" fill="{INK_MAIN}">{esc(v)}</text>'
        )

    spine_bands = "".join(
        f'<rect x="440" y="{by}" width="22" height="4" rx="1" fill="#0E251C" opacity="0.62"/>'
        f'<line x1="441" y1="{by}" x2="461" y2="{by}" stroke="{GOLD_FOIL}" stroke-opacity="0.48" stroke-width="0.8"/>'
        for by in (82, 140, 238, 296)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Kazi Mustafijur Rahaman — Opening Book Editorial Profile">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="26"/></clipPath>
    <clipPath id="{uid}-cov-clip"><path d="M 440 36 H 800 A 14 14 0 0 1 814 50 V 330 A 14 14 0 0 1 800 344 H 440 Z"/></clipPath>
    <clipPath id="{uid}-r-clip"><path d="M 440 40 H 796 A 12 12 0 0 1 808 52 V 328 A 12 12 0 0 1 796 340 H 440 Z"/></clipPath>
    <clipPath id="{uid}-l-clip"><path d="M 440 40 H 84 A 12 12 0 0 0 72 52 V 328 A 12 12 0 0 0 84 340 H 440 Z"/></clipPath>
    {editorial_shadow_defs(uid)}
    <linearGradient id="{uid}-cover" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#295945"/>
      <stop offset="50%" stop-color="{FOREST}"/>
      <stop offset="100%" stop-color="{FOREST_DARK}"/>
    </linearGradient>
    <linearGradient id="{uid}-cover-spine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0E241B"/>
      <stop offset="48%" stop-color="#1E4435"/>
      <stop offset="100%" stop-color="#122B21"/>
    </linearGradient>
    <linearGradient id="{uid}-foil-sheen" x1="0%" y1="0%" x2="100%" y2="100%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="43%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF7E2" stop-opacity="0.24"/>
      <stop offset="57%" stop-color="#FFF7E2" stop-opacity="0"/>
      <stop offset="100%" stop-color="#FFF7E2" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate"
                        values="-1.3 0;1.5 0;1.5 0" keyTimes="0;0.24;1" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="{uid}-cast-r" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1D1913" stop-opacity="0.38"/>
      <stop offset="48%" stop-color="#1D1913" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#1D1913" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-shade-l" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1D1913" stop-opacity="0.30"/>
      <stop offset="65%" stop-color="#1D1913" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#1D1913" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="{uid}-page-l" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PAPER}"/>
      <stop offset="92%" stop-color="{PAPER}"/>
      <stop offset="100%" stop-color="#ECE6DA"/>
    </linearGradient>
    <linearGradient id="{uid}-page-r" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#EFE9DE"/>
      <stop offset="8%" stop-color="{PAPER}"/>
      <stop offset="100%" stop-color="{PAPER}"/>
    </linearGradient>
  </defs>

  <style>
    {font_css}
    .orb-a {{ animation: driftA 11s ease-in-out infinite alternate; }}
    .orb-b {{ animation: driftB 14s ease-in-out infinite alternate; }}
    .orb-c {{ animation: driftC 10s ease-in-out infinite alternate; }}

    /* Smooth continuous float and inverse desk shadow */
    .book-float {{ animation: bookBob 6.4s ease-in-out infinite alternate; }}
    .desk-breathe {{ animation: deskBreath 6.4s ease-in-out infinite alternate; }}
    .gh-float {{ animation: ghBob 5.0s ease-in-out infinite alternate; }}

    /* Single smooth 16s cycle using per-segment timing functions to prevent jitter */
    .book-stage {{ animation: slideCenter 16s linear infinite; }}
    .desk-stage {{ animation: slideCenter 16s linear infinite; }}
    .left-desk-shadow {{ animation: leftDesk 16s linear infinite; }}

    .front-cover {{ transform-origin: 440px 190px; animation: coverSwing 16s linear infinite; }}
    .cover-light {{ animation: covAngleLight 16s linear infinite; }}
    .right-cast {{ transform-origin: 440px 190px; animation: castSweep 16s linear infinite; }}

    .left-page {{ transform-origin: 440px 190px; animation: leftUnfold 16s linear infinite; }}
    .left-shade {{ animation: leftShade 16s linear infinite; }}

    .rule-draw {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: ruleLoop 16s linear infinite; }}
    .tag-vis {{ animation: tagVis 16s linear infinite; }}
    .tag-bob-a {{ animation: tagBobA 4.8s ease-in-out infinite alternate; }}
    .tag-bob-b {{ animation: tagBobB 5.4s ease-in-out infinite alternate; }}
    .ribbon-sway {{ transform-box: fill-box; transform-origin: top center; animation: ribReact 16s ease-in-out infinite; }}
    .dot-ping {{ transform-box: fill-box; transform-origin: center; animation: dPing 2.8s ease-out infinite; }}

    @keyframes slideCenter {{
      0%, 12% {{ transform: translateX(-187px); animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      26% {{ transform: translateX(0px); }}
      80% {{ transform: translateX(0px); animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      94%, 100% {{ transform: translateX(-187px); }}
    }}
    @keyframes leftDesk {{
      0%, 19% {{ opacity: 0; transform: scaleX(0.08); animation-timing-function: cubic-bezier(0.15, 0.5, 0.2, 1); }}
      26% {{ opacity: 0.14; transform: scaleX(1); }}
      80% {{ opacity: 0.14; transform: scaleX(1); animation-timing-function: cubic-bezier(0.45, 0, 0.85, 0.5); }}
      87%, 100% {{ opacity: 0; transform: scaleX(0.08); }}
    }}

    /* Seamless 2-half S-curve: ease-in to 90deg spine, ease-out to flat */
    @keyframes coverSwing {{
      0%, 12% {{ transform: scaleX(1) skewY(0deg); opacity: 1; animation-timing-function: cubic-bezier(0.45, 0, 0.85, 0.5); }}
      19% {{ transform: scaleX(0) skewY(-2.8deg); opacity: 1; }}
      19.01%, 86.99% {{ transform: scaleX(0) skewY(-2.8deg); opacity: 0; }}
      87% {{ transform: scaleX(0) skewY(-2.8deg); opacity: 1; animation-timing-function: cubic-bezier(0.15, 0.5, 0.2, 1); }}
      94%, 100% {{ transform: scaleX(1) skewY(0deg); opacity: 1; }}
    }}
    @keyframes covAngleLight {{
      0%, 12% {{ opacity: 0; animation-timing-function: ease-in-out; }}
      16.5% {{ opacity: 0.22; animation-timing-function: ease-in-out; }}
      19%, 87% {{ opacity: 0; animation-timing-function: ease-in-out; }}
      89.5% {{ opacity: 0.20; animation-timing-function: ease-in-out; }}
      94%, 100% {{ opacity: 0; }}
    }}
    @keyframes castSweep {{
      0%, 12% {{ transform: scaleX(1); opacity: 0.38; animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      26% {{ transform: scaleX(0.02); opacity: 0; }}
      80% {{ transform: scaleX(0.02); opacity: 0; animation-timing-function: cubic-bezier(0.37, 0, 0.22, 1); }}
      94%, 100% {{ transform: scaleX(1); opacity: 0.38; }}
    }}

    /* Matching positive skewY unfolds the left page smoothly from the exact vertical seam */
    @keyframes leftUnfold {{
      0%, 18.99% {{ transform: scaleX(0) skewY(2.8deg); opacity: 0; }}
      19% {{ transform: scaleX(0) skewY(2.8deg); opacity: 1; animation-timing-function: cubic-bezier(0.15, 0.5, 0.2, 1); }}
      26% {{ transform: scaleX(1) skewY(0deg); opacity: 1; }}
      80% {{ transform: scaleX(1) skewY(0deg); opacity: 1; animation-timing-function: cubic-bezier(0.45, 0, 0.85, 0.5); }}
      87% {{ transform: scaleX(0) skewY(2.8deg); opacity: 1; }}
      87.01%, 100% {{ transform: scaleX(0) skewY(2.8deg); opacity: 0; }}
    }}
    @keyframes leftShade {{
      0%, 19% {{ opacity: 0.30; animation-timing-function: cubic-bezier(0.15, 0.5, 0.2, 1); }}
      26% {{ opacity: 0; }}
      80% {{ opacity: 0; animation-timing-function: cubic-bezier(0.45, 0, 0.85, 0.5); }}
      87%, 100% {{ opacity: 0.30; }}
    }}

    @keyframes ruleLoop {{
      0%, 24% {{ stroke-dashoffset: 1; animation-timing-function: cubic-bezier(0.16, 1, 0.3, 1); }}
      31% {{ stroke-dashoffset: 0; }}
      79% {{ stroke-dashoffset: 0; animation-timing-function: ease-in; }}
      83%, 100% {{ stroke-dashoffset: 1; }}
    }}
    @keyframes tagVis {{
      0%, 25% {{ opacity: 0; transform: translateY(6px); animation-timing-function: cubic-bezier(0.16, 1, 0.3, 1); }}
      29.5% {{ opacity: 1; transform: translateY(0); }}
      77.5% {{ opacity: 1; transform: translateY(0); animation-timing-function: ease-in; }}
      81.5%, 100% {{ opacity: 0; transform: translateY(6px); }}
    }}
    @keyframes ribReact {{
      0%, 12% {{ transform: rotate(-1.2deg); }}
      20% {{ transform: rotate(5.2deg); }}
      29% {{ transform: rotate(-2.0deg); }}
      52% {{ transform: rotate(1.8deg); }}
      78% {{ transform: rotate(-1.5deg); }}
      88% {{ transform: rotate(-5.5deg); }}
      95%, 100% {{ transform: rotate(-1.2deg); }}
    }}
    @keyframes bookBob {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-4.5px); }} }}
    @keyframes ghBob {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-5.5px); }} }}
    @keyframes deskBreath {{ from {{ opacity: 1; }} to {{ opacity: 0.74; }} }}
    @keyframes tagBobA {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-5px); }} }}
    @keyframes tagBobB {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(4.5px); }} }}
    @keyframes driftA {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-32px, 18px); }} }}
    @keyframes driftB {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(28px, -18px); }} }}
    @keyframes driftC {{ from {{ transform: translate(0, 0) scale(1); }} to {{ transform: translate(16px, 12px) scale(1.06); }} }}
    @keyframes dPing {{ 0% {{ transform: scale(1); opacity: 0.7; }} 100% {{ transform: scale(2.6); opacity: 0; }} }}

    @media (prefers-reduced-motion: reduce) {{
      .orb-a, .orb-b, .orb-c, .book-float, .gh-float, .desk-breathe, .tag-bob-a, .tag-bob-b, .ribbon-sway, .dot-ping {{ animation: none; }}
      .book-stage, .desk-stage, .left-page {{ animation: none; transform: none; opacity: 1; }}
      .left-desk-shadow {{ animation: none; transform: none; opacity: 0.14; }}
      .front-cover, .right-cast, .left-shade {{ display: none; }}
      .tag-vis {{ opacity: 1; animation: none; transform: none; }}
      .rule-draw {{ stroke-dashoffset: 0; animation: none; }}
    }}
  </style>

  <!-- Warm Parchment Canvas + Animated All-Around Ambient Glow -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="26" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse class="orb-a" cx="730" cy="64" rx="295" ry="185" fill="url(#{uid}-glow-green)"/>
    <ellipse class="orb-b" cx="145" cy="332" rx="280" ry="175" fill="url(#{uid}-glow-sand)"/>
    <ellipse class="orb-c" cx="440" cy="196" rx="345" ry="145" fill="#FFFFFF" opacity="0.46"/>
  </g>

  <!-- Floating GitHub Medallion in Top-Right Corner -->
  {floating_github_badge(uid, x=824, y=26, size=38)}

  <!-- Grounded Desk Contact Shadow -->
  <g class="desk-breathe">
    <g class="desk-stage" filter="url(#{uid}-desk-blur)">
      <ellipse cx="627" cy="358" rx="184" ry="12" fill="#2B261E" opacity="0.16"/>
      <ellipse class="left-desk-shadow" style="transform-origin: 440px 358px" cx="256" cy="358" rx="180" ry="12" fill="#2B261E"/>
    </g>
  </g>

  <g class="book-float">
    <g class="book-stage">
      <!-- Reactive Silk Bookmark Ribbon -->
      <g class="ribbon-sway">
        <path d="M 434 336 H 446 V 370 L 440 362 L 434 370 Z" fill="{RIBBON}"/>
        <line x1="440" y1="336" x2="440" y2="362" stroke="#D9A89E" stroke-opacity="0.35" stroke-width="0.9"/>
      </g>

      <!-- RIGHT PAGE (content printed directly onto page so cover uncovers it smoothly) -->
      <g>
        <path d="M 440 48 H 804 A 12 12 0 0 1 816 60 V 336 A 12 12 0 0 1 804 348 H 440 Z" fill="#EAE3D5" stroke="{BORDER}" stroke-width="1"/>
        <path d="M 440 44 H 800 A 12 12 0 0 1 812 56 V 332 A 12 12 0 0 1 800 344 H 440 Z" fill="{PAPER_ALT}" stroke="{BORDER}" stroke-width="1"/>
        <path d="M 440 40 H 796 A 12 12 0 0 1 808 52 V 328 A 12 12 0 0 1 796 340 H 440 Z" fill="url(#{uid}-page-r)" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>

        <text x="472" y="72" font-family='{FONT_MONO}' font-size="9.6" font-weight="600" letter-spacing="1.1" fill="{INK_MUTED}">PROFILE / PREPARED</text>
        <text x="778" y="72" text-anchor="end" font-family='{FONT_MONO}' font-size="9.4" fill="{INK_MUTED}">02</text>

        <text x="472" y="112" font-family='{FONT_SERIF}' font-size="23" font-weight="600" letter-spacing="-0.4" fill="{INK_MAIN}">Everything in</text>
        <text x="472" y="137" font-family='{FONT_SERIF}' font-size="23" font-style="italic" font-weight="500" letter-spacing="-0.3" fill="{FOREST}">steady motion.</text>

        {''.join(rows_svg)}

        <text x="472" y="320" font-family='{FONT_MONO}' font-size="9.2" font-weight="600" letter-spacing="0.9" fill="{FOREST}">✓ OPEN SOURCE · @K-M-RAHAMAN</text>

        <g clip-path="url(#{uid}-r-clip)">
          <rect class="right-cast" x="440" y="40" width="368" height="300" fill="url(#{uid}-cast-r)"/>
        </g>
      </g>

      <!-- LEFT PAGE (unfolds cleanly at 60fps without filter re-rasterization jitter) -->
      <g class="left-page">
        <path d="M 440 48 H 76 A 12 12 0 0 0 64 60 V 336 A 12 12 0 0 0 76 348 H 440 Z" fill="#EAE3D5" stroke="{BORDER}" stroke-width="1"/>
        <path d="M 440 44 H 80 A 12 12 0 0 0 68 56 V 332 A 12 12 0 0 0 80 344 H 440 Z" fill="{PAPER_ALT}" stroke="{BORDER}" stroke-width="1"/>
        <path d="M 440 40 H 84 A 12 12 0 0 0 72 52 V 328 A 12 12 0 0 0 84 340 H 440 Z" fill="url(#{uid}-page-l)" stroke="{BORDER}" stroke-width="1"/>

        <rect x="424" y="40" width="32" height="300" fill="url(#{uid}-spine)"/>
        <line x1="440" y1="40" x2="440" y2="340" stroke="#2B261E" stroke-opacity="0.14" stroke-width="1"/>

        <circle class="dot-ping" cx="104" cy="68" r="3.4" fill="{FOREST}"/>
        <circle cx="104" cy="68" r="3.1" fill="{FOREST}"/>
        <text x="115" y="71.5" font-family='{FONT_MONO}' font-size="9.6" font-weight="600" letter-spacing="1.05" fill="{INK_MUTED}">B.TECH CSE (AI/ML)</text>
        <text x="410" y="71.5" text-anchor="end" font-family='{FONT_MONO}' font-size="9.4" fill="{INK_MUTED}">01</text>

        <text x="102" y="134" font-family='{FONT_SERIF}' font-size="35" font-weight="600" letter-spacing="-0.8" fill="{INK_MAIN}">Kazi Mustafijur</text>
        <text x="102" y="172" font-family='{FONT_SERIF}' font-size="35" font-style="italic" font-weight="500" letter-spacing="-0.6" fill="{FOREST}">Rahaman</text>

        <text x="102" y="212" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">Aspiring AI Engineer exploring Machine Learning,</text>
        <text x="102" y="232" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">Problem Solving &amp; Full Stack Development.</text>

        <line class="rule-draw" x1="102" y1="264" x2="404" y2="264" pathLength="1" stroke="{BORDER}" stroke-width="1"/>
        <line class="rule-draw" x1="102" y1="286" x2="340" y2="286" pathLength="1" stroke="{BORDER_SOFT}" stroke-width="1"/>
        <text x="102" y="320" font-family='{FONT_SERIF}' font-size="12.5" font-style="italic" fill="{INK_MUTED}">Consistently building and learning.</text>

        <g clip-path="url(#{uid}-l-clip)">
          <rect class="left-shade" x="72" y="40" width="368" height="300" fill="url(#{uid}-shade-l)"/>
        </g>
      </g>

      <!-- LUXURY CLOTH-BOUND HARDCOVER FRONT PAGE (smooth 60fps turn) -->
      <g class="front-cover">
        <path d="M 796 42 H 812 A 10 10 0 0 1 820 52 V 328 A 10 10 0 0 1 812 338 H 796 Z" fill="#EFE8DA" stroke="#D5C8B0" stroke-width="1"/>
        <line x1="816" y1="50" x2="816" y2="330" stroke="#D8CEBA" stroke-width="1"/>

        <path d="M 440 36 H 800 A 14 14 0 0 1 814 50 V 330 A 14 14 0 0 1 800 344 H 440 Z" fill="url(#{uid}-cover)"/>
        <g clip-path="url(#{uid}-cov-clip)">
          <rect x="440" y="36" width="374" height="308" filter="url(#{uid}-linen)" opacity="0.065"/>
          <rect x="440" y="36" width="22" height="308" fill="url(#{uid}-cover-spine)"/>
          <rect x="440" y="36" width="374" height="308" fill="url(#{uid}-foil-sheen)"/>
          <rect class="cover-light" x="440" y="36" width="374" height="308" fill="#FFF7E2"/>
        </g>

        <line x1="462" y1="36" x2="462" y2="344" stroke="#0C2018" stroke-width="1.6"/>
        <line x1="464" y1="36" x2="464" y2="344" stroke="{GOLD_FOIL}" stroke-opacity="0.30" stroke-width="1"/>
        {spine_bands}

        <rect x="480" y="54" width="316" height="272" rx="6" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.46" stroke-width="1"/>
        <rect x="486" y="60" width="304" height="260" rx="4" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.20" stroke-width="0.9"/>
        {cover_corner_brackets(480, 54, 316, 272, arm=12)}

        <text x="638" y="88" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.6" font-weight="600" letter-spacing="2.2" fill="{GOLD_FOIL}" opacity="0.88">ENGINEERING FOLIO · VOL. I</text>

        <line x1="538" y1="126" x2="608" y2="126" stroke="{GOLD_FOIL}" stroke-opacity="0.32" stroke-width="1"/>
        <line x1="668" y1="126" x2="738" y2="126" stroke="{GOLD_FOIL}" stroke-opacity="0.32" stroke-width="1"/>
        <polygon points="638,106 658,126 638,146 618,126" fill="#F5F2EB" fill-opacity="0.06" stroke="{GOLD_FOIL}" stroke-opacity="0.72" stroke-width="1.1"/>
        <polygon points="638,110.5 653.5,126 638,141.5 622.5,126" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.28" stroke-width="0.8"/>
        <text x="638" y="130" text-anchor="middle" font-family='{FONT_SERIF}' font-size="10.8" font-weight="600" letter-spacing="0.8" fill="{GOLD_FOIL}">KMR</text>

        <text x="638" y="188" text-anchor="middle" font-family='{FONT_SERIF}' font-size="27" font-weight="600" letter-spacing="-0.4" fill="#FAF7F0">Kazi Mustafijur</text>
        <text x="638" y="220" text-anchor="middle" font-family='{FONT_SERIF}' font-size="27" font-style="italic" font-weight="500" fill="{GOLD_FOIL}">Rahaman</text>

        <text x="638" y="250" text-anchor="middle" font-family='{FONT_SANS}' font-size="11.2" font-weight="500" fill="#C9D9D0">B.Tech CSE (AI / ML) · Aspiring AI Engineer</text>

        <line x1="566" y1="274" x2="710" y2="274" stroke="{GOLD_FOIL}" stroke-opacity="0.34" stroke-width="1"/>
        <text x="638" y="300" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.4" letter-spacing="1.8" fill="#A4C0B2">KOLKATA · OPEN SOURCE EDITION</text>
      </g>
    </g>

    <!-- Floating Editorial Paper Notes -->
    <g class="tag-vis">
      <g class="tag-bob-a">
        <rect x="270" y="16" width="188" height="40" rx="11" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-float-shadow)"/>
        <rect x="280" y="25" width="22" height="22" rx="6" fill="{FOREST_SOFT}"/>
        <circle cx="291" cy="36" r="3.4" fill="{FOREST}"/>
        <text x="311" y="34" font-family='{FONT_SANS}' font-size="10.2" font-weight="600" fill="{INK_MAIN}">AI Intern · CodeAlpha</text>
        <text x="311" y="47" font-family='{FONT_MONO}' font-size="8.6" fill="{INK_MUTED}">Machine Learning &amp; Web</text>
      </g>

      <g class="tag-bob-b">
        <rect x="656" y="324" width="188" height="42" rx="11" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-float-shadow)"/>
        <rect x="666" y="334" width="22" height="22" rx="6" fill="{SAND_TINT}"/>
        <circle cx="677" cy="345" r="3.4" fill="{WARM_GOLD}"/>
        <text x="697" y="343" font-family='{FONT_SANS}' font-size="10.2" font-weight="600" fill="{INK_MAIN}">Kolkata, India</text>
        <text x="697" y="356" font-family='{FONT_MONO}' font-size="8.6" fill="{INK_MUTED}">UTC+5:30 · Open Source</text>
      </g>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Editorial Contact Plates (Primary Forest Button with Sweeping Foil Sheen)
# ---------------------------------------------------------------------------
def contact_icon(kind: str) -> str:
    if kind == "repo":
        return (
            f'<g fill="none" stroke="{FOREST}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="19" y="17.5" width="14" height="17" rx="2.5"/>'
            '<line x1="22.5" y1="22.5" x2="29.5" y2="22.5"/>'
            '<line x1="22.5" y1="26.5" x2="27.5" y2="26.5"/></g>'
        )
    if kind == "linkedin":
        return (
            f'<g fill="none" stroke="{FOREST}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="19" y="18.5" width="15" height="15" rx="3"/>'
            '<line x1="23.2" y1="25" x2="23.2" y2="29.5"/>'
            f'<circle cx="23.2" cy="22.2" r="0.6" fill="{FOREST}"/>'
            '<path d="M 26.5 29.5 V 25.2 C 26.5 24.1 30.2 24.1 30.2 26 V 29.5"/></g>'
        )
    return (
        f'<g fill="none" stroke="{FOREST}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="18.5" y="19.5" width="16" height="12.5" rx="2.5"/>'
        '<polyline points="20,21.5 26.5,26.8 33,21.5"/></g>'
    )


def render_contact(slug: str, label: str, kind: str, idx: int, embedder: FontEmbedder) -> str:
    font_css = embedder.css(f"{label} ↗")
    delay = 0.12 + idx * 0.06
    is_primary = kind == "repo"
    bg = FOREST if is_primary else PAPER
    fg = "#F7F5EF" if is_primary else INK_MAIN
    arrow = "#C4D8CE" if is_primary else INK_MUTED
    border = FOREST if is_primary else BORDER
    icon = contact_icon(kind).replace(FOREST, "#F7F5EF") if is_primary else contact_icon(kind)

    sheen_defs = ""
    sheen_rect = ""
    if is_primary:
        sheen_defs = f"""
        <defs>
          <clipPath id="{slug}-c"><rect x="1" y="1" width="282" height="52" rx="14"/></clipPath>
          <linearGradient id="{slug}-sh" x1="0%" y1="0%" x2="100%" y2="0%" gradientUnits="objectBoundingBox">
            <stop offset="0%" stop-color="#FFF7E2" stop-opacity="0"/>
            <stop offset="44%" stop-color="#FFF7E2" stop-opacity="0"/>
            <stop offset="50%" stop-color="#FFF7E2" stop-opacity="0.20"/>
            <stop offset="56%" stop-color="#FFF7E2" stop-opacity="0"/>
            <stop offset="100%" stop-color="#FFF7E2" stop-opacity="0"/>
            <animateTransform attributeName="gradientTransform" type="translate"
                              values="-1.3 0;1.5 0;1.5 0" keyTimes="0;0.25;1" dur="7s" repeatCount="indefinite"/>
          </linearGradient>
        </defs>
        """
        sheen_rect = f'<g clip-path="url(#{slug}-c)"><rect x="1" y="1" width="282" height="52" fill="url(#{slug}-sh)"/></g>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="284" height="54" viewBox="0 0 284 54" role="img" aria-label="{esc(label)}">
  {sheen_defs}
  <style>
    {font_css}
    .in {{ opacity: 0; animation: cIn 0.65s cubic-bezier(0.16, 1, 0.3, 1) {delay:.2f}s forwards; }}
    .arr {{ animation: aNudge {4.2 + idx * 0.5:.1f}s ease-in-out infinite alternate; }}
    @keyframes cIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes aNudge {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(2px, -1.5px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} .arr {{ animation: none; }} }}
  </style>
  <g class="in">
    <rect x="1" y="1" width="282" height="52" rx="14" fill="{bg}" stroke="{border}" stroke-width="1"/>
    {sheen_rect}
    {icon}
    <text x="46" y="31.5" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{fg}">{esc(label)}</text>
    <g class="arr"><text x="266" y="31.5" text-anchor="end" font-family='{FONT_SANS}' font-size="14" fill="{arrow}">↗</text></g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. Editorial Folio Project Cards (Zero Icons, Zero Top Lines, Floating Sheen)
# ---------------------------------------------------------------------------
def render_project(proj: dict[str, Any], stars: int | None, idx: int, embedder: FontEmbedder) -> str:
    uid = proj["slug"]
    show_stars = stars is not None and stars >= 5
    star_txt = f"★ {stars}" if show_stars else ""
    font_css = embedder.css(
        f"{proj['index']} {proj['title']} {proj['line1']} {proj['line2']} {proj['stack']} {star_txt} GitHub ↗"
    )
    delay = 0.14 + idx * 0.08
    star_svg = (
        f'<rect x="352" y="23" width="52" height="22" rx="11" fill="{FOREST_SOFT}" stroke="{BORDER}" stroke-width="1"/>'
        f'<text x="378" y="37.5" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="10.2" font-weight="600" fill="{FOREST}">{esc(star_txt)}</text>'
        if show_stars
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="432" height="196" viewBox="0 0 432 196" role="img" aria-label="{esc(proj['title'])} — {esc(proj['index'])}">
  <defs>
    <clipPath id="{uid}-clip"><rect x="1" y="1" width="430" height="194" rx="20"/></clipPath>
    <radialGradient id="{uid}-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{proj['glow']}" stop-opacity="0.18"/>
      <stop offset="60%" stop-color="{proj['glow']}" stop-opacity="0.045"/>
      <stop offset="100%" stop-color="{proj['glow']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-sand" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#D4A66A" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#D4A66A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-sheen" x1="0%" y1="0%" x2="100%" y2="100%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="44%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.48"/>
      <stop offset="56%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate"
                        values="-1.4 0;1.6 0;1.6 0" keyTimes="0;0.24;1" dur="10.5s" begin="{idx * 1.4:.1f}s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .enter {{ opacity: 0; animation: cardIn 0.72s cubic-bezier(0.16, 1, 0.3, 1) {delay:.2f}s forwards; }}
    .drift-a {{ animation: pDriftA {6.8 + idx * 0.6:.1f}s ease-in-out infinite alternate; }}
    .drift-b {{ animation: pDriftB {8.2 + idx * 0.5:.1f}s ease-in-out infinite alternate; }}
    .div-draw {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: drawDiv 0.9s cubic-bezier(0.16, 1, 0.3, 1) {delay + 0.18:.2f}s forwards; }}
    .go-link {{ animation: goNudge {4.6 + idx * 0.4:.1f}s ease-in-out infinite alternate; }}
    @keyframes cardIn {{ from {{ opacity: 0; transform: translateY(7px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes pDriftA {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-18px, 12px); }} }}
    @keyframes pDriftB {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(14px, -10px); }} }}
    @keyframes drawDiv {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes goNudge {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(2.5px); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .enter {{ opacity: 1; animation: none; }}
      .drift-a, .drift-b, .go-link {{ animation: none; }}
      .div-draw {{ stroke-dashoffset: 0; animation: none; }}
    }}
  </style>
  <g class="enter">
    <rect x="1" y="1" width="430" height="194" rx="20" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <g clip-path="url(#{uid}-clip)">
      <ellipse class="drift-a" cx="382" cy="24" rx="170" ry="110" fill="url(#{uid}-glow)"/>
      <ellipse class="drift-b" cx="42" cy="184" rx="135" ry="82" fill="url(#{uid}-sand)"/>
      <rect x="1" y="1" width="430" height="194" fill="url(#{uid}-sheen)"/>
    </g>
    <rect x="2" y="2" width="428" height="192" rx="19" fill="none" stroke="#FFFFFF" stroke-opacity="0.88" stroke-width="1"/>

    <text x="26" y="38" font-family='{FONT_MONO}' font-size="10" font-weight="600" letter-spacing="1.1" fill="{INK_MUTED}">{esc(proj['index'])}</text>
    {star_svg}

    <text x="26" y="79" font-family='{FONT_SERIF}' font-size="27" font-weight="600" letter-spacing="-0.6" fill="{proj['title_color']}">{esc(proj['title'])}</text>

    <text x="26" y="109" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">{esc(proj['line1'])}</text>
    <text x="26" y="128" font-family='{FONT_SANS}' font-size="13.2" fill="{INK_SEC}">{esc(proj['line2'])}</text>

    <line class="div-draw" x1="26" y1="152" x2="406" y2="152" pathLength="1" stroke="{BORDER_SOFT}" stroke-width="1"/>
    <text x="26" y="175" font-family='{FONT_MONO}' font-size="10.4" fill="{INK_MUTED}">{esc(proj['stack'])}</text>
    <g class="go-link">
      <text x="404" y="175" text-anchor="end" font-family='{FONT_SANS}' font-size="12" font-weight="600" fill="{FOREST}">GitHub ↗</text>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 4. Open Two-Page Book Spread for Stats (Contributions + Languages)
# ---------------------------------------------------------------------------
def render_stats_book(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str | None:
    contrib = data["contributions"]
    langs = data["languages"]
    if not contrib and not langs:
        return None

    weeks = contrib["weeks"][-52:] if (contrib and contrib.get("weeks")) else []
    exact = bool(contrib and contrib.get("has_exact_counts"))
    weekly_vals = [
        sum(d["count"] for d in wk) if exact else sum(d["level"] for d in wk)
        for wk in weeks
    ]
    max_v = max(weekly_vals) if weekly_vals else 0

    top_langs = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:6] if langs else []
    total_lang = sum(v for _, v in top_langs) if top_langs else 0

    total = contrib.get("total") if contrib else None
    active_days = contrib.get("active_days", 0) if contrib else 0
    long_s = contrib.get("longest_streak", 0) if contrib else 0
    cur_s = contrib.get("current_streak", 0) if contrib else 0
    basis = data["lang_basis"]

    contrib_sub = f"{total:,} in the last year" if total is not None else "52-week contribution curve"

    corpus = (
        f"PAGE 01 PAGE 02 CONTRIBUTIONS LANGUAGES Year in motion. Tools of craft. {contrib_sub} {basis} "
        "LIVE GITHUB DATA ACTIVE DAYS BEST STREAK CURRENT WEEKLY AVG Peak /wk Week "
        "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec "
        + " ".join(n for n, _ in top_langs)
    )
    font_css = embedder.css(corpus)

    if mobile:
        uid = "stb-m"
        w, h = 480, 560
        px_l, px_r, py_t, py_b = 42.0, 438.0, 122.0, 198.0
        chart_svg = ""
        if max_v > 0:
            step = (px_r - px_l) / max(len(weekly_vals) - 1, 1)
            pts = [(px_l + i * step, py_b - (v / max_v) * (py_b - py_t)) for i, v in enumerate(weekly_vals)]
            peak_i = max(range(len(weekly_vals)), key=lambda i: weekly_vals[i])
            peak_x, peak_y = pts[peak_i]
            line_d = build_monotone_path(pts)
            area_d = f"{line_d} L {pts[-1][0]:.2f} {py_b:.2f} L {pts[0][0]:.2f} {py_b:.2f} Z"
            months = extract_month_markers(weeks, px_l, step, 8.5)
            m_svg = "".join(
                f'<text x="{mx:.1f}" y="{py_b + 16:.1f}" font-family=\'{FONT_MONO}\' font-size="8.6" fill="{INK_MUTED}">{esc(ml)}</text>'
                for mx, ml in months
            )
            chart_svg = f"""
            <line x1="{px_l}" y1="{py_t}" x2="{px_r}" y2="{py_t}" stroke="{BORDER_SOFT}" stroke-width="1" stroke-dasharray="3 4"/>
            <line x1="{px_l}" y1="{py_b}" x2="{px_r}" y2="{py_b}" stroke="{BORDER}" stroke-width="1"/>
            <path class="area" d="{area_d}" fill="url(#{uid}-area)"/>
            <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="{FOREST}" stroke-width="2.2" stroke-linecap="round"/>
            <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="url(#{uid}-pulse-line)" stroke-width="2.6" stroke-linecap="round"/>
            <circle class="peak-ring" cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.2" fill="{FOREST}"/>
            <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="3.6" fill="{PAPER}" stroke="{FOREST}" stroke-width="2.2"/>
            {m_svg}
            """

        bar_x, bar_y, bar_w, bar_h = 42.0, 356.0, 396.0, 10.0
        cur_x = bar_x
        segs = []
        rows_svg = []
        if total_lang > 0:
            for i, (name, sz) in enumerate(top_langs):
                sw = (sz / total_lang) * bar_w
                col = lang_color(name, i)
                segs.append(
                    f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(sw - (2.0 if i < len(top_langs) - 1 else 0), 3.0):.2f}" height="{bar_h}" fill="{col}"/>'
                )
                cur_x += sw
                pct = (sz / total_lang) * 100.0
                ry = 392 + i * 24
                fw = max(6.0, (pct / 100.0) * bar_w)
                rows_svg.append(
                    f'<circle cx="46" cy="{ry - 3.5}" r="3.6" fill="{col}"/>'
                    f'<text x="58" y="{ry}" font-family=\'{FONT_SANS}\' font-size="12" font-weight="600" fill="{INK_MAIN}">{esc(name)}</text>'
                    f'<text x="438" y="{ry}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="10.8" font-weight="600" fill="{col}">{pct:.1f}%</text>'
                    f'<rect x="42" y="{ry + 6}" width="{bar_w:.0f}" height="3.8" rx="1.9" fill="{TRACK}"/>'
                    f'<rect class="bar-fill" style="animation-delay:{0.20 + i * 0.09:.2f}s" x="42" y="{ry + 6}" width="{fw:.1f}" height="3.8" rx="1.9" fill="{col}"/>'
                )

        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Contributions and Languages Folio">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="24"/></clipPath>
    <clipPath id="{uid}-bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>
    {editorial_shadow_defs(uid)}
    <linearGradient id="{uid}-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{FOREST}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{FOREST}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-pulse-line" x1="0%" y1="0%" x2="100%" y2="0%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="44%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7FD3AE" stop-opacity="0.95"/>
      <stop offset="56%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="100%" stop-color="#6BB896" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1.2 0;1.4 0" keyTimes="0;1" dur="5.2s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>
    {font_css}
    .spline {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: drawSpline 1.4s cubic-bezier(0.16, 1, 0.3, 1) 0.2s forwards; }}
    .area {{ opacity: 0; animation: aIn 0.8s ease 0.55s forwards; }}
    .peak-ring {{ transform-box: fill-box; transform-origin: center; animation: pPing 3.0s ease-out 1.4s infinite; }}
    .bar-fill {{ transform-box: fill-box; transform-origin: left center; animation: bIn 0.95s cubic-bezier(0.16, 1, 0.3, 1) backwards; }}
    @keyframes drawSpline {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes aIn {{ to {{ opacity: 1; }} }}
    @keyframes pPing {{ 0% {{ transform: scale(1); opacity: 0.65; }} 100% {{ transform: scale(2.7); opacity: 0; }} }}
    @keyframes bIn {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    @media (prefers-reduced-motion: reduce) {{ .spline {{ stroke-dashoffset: 0; animation: none; }} .area {{ opacity: 1; animation: none; }} .bar-fill, .peak-ring {{ animation: none; }} }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="24" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse cx="420" cy="60" rx="185" ry="125" fill="url(#{uid}-glow-green)"/>
    <ellipse cx="70" cy="500" rx="185" ry="125" fill="url(#{uid}-glow-sand)"/>
  </g>
  <rect x="20" y="20" width="440" height="252" rx="16" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>
  <text x="42" y="48" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" letter-spacing="1.0" fill="{INK_MUTED}">PAGE 01 / CONTRIBUTIONS</text>
  <text x="42" y="80" font-family='{FONT_SERIF}' font-size="22" font-weight="600" fill="{INK_MAIN}">Year in motion.</text>
  <text x="438" y="80" text-anchor="end" font-family='{FONT_MONO}' font-size="10.2" font-weight="600" fill="{FOREST}">{esc(contrib_sub)}</text>
  {chart_svg}
  <line x1="42" y1="228" x2="438" y2="228" stroke="{BORDER_SOFT}" stroke-width="1"/>
  <text x="42" y="252" font-family='{FONT_MONO}' font-size="9.5" fill="{INK_MUTED}">ACTIVE: {active_days}d · BEST STREAK: {long_s}d</text>

  <rect x="20" y="286" width="440" height="254" rx="16" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>
  <text x="42" y="314" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" letter-spacing="1.0" fill="{INK_MUTED}">PAGE 02 / LANGUAGES</text>
  <text x="438" y="314" text-anchor="end" font-family='{FONT_MONO}' font-size="9.2" fill="{INK_MUTED}">{esc(basis)}</text>
  <text x="42" y="342" font-family='{FONT_SERIF}' font-size="20" font-weight="600" fill="{INK_MAIN}">Tools of craft.</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{TRACK}"/>
  <g clip-path="url(#{uid}-bar)"><g class="bar-fill" style="animation-delay:0.15s">{''.join(segs)}</g></g>
  {''.join(rows_svg)}
</svg>
"""

    uid = "stb-d"
    w, h = 880, 394

    px_l, px_r = 84.0, 408.0
    py_t, py_b = 152.0, 248.0
    chart_svg = ""
    if max_v > 0:
        step = (px_r - px_l) / max(len(weekly_vals) - 1, 1)
        pts = [(px_l + i * step, py_b - (v / max_v) * (py_b - py_t)) for i, v in enumerate(weekly_vals)]
        peak_i = max(range(len(weekly_vals)), key=lambda i: weekly_vals[i])
        peak_x, peak_y = pts[peak_i]
        line_d = build_monotone_path(pts)
        area_d = f"{line_d} L {pts[-1][0]:.2f} {py_b:.2f} L {pts[0][0]:.2f} {py_b:.2f} Z"
        mid_y = (py_t + py_b) / 2.0

        try:
            peak_mon = date.fromisoformat(weeks[peak_i][0]["date"]).strftime("%b %d").replace(" 0", " ")
        except Exception:
            peak_mon = ""
        peak_txt = (
            f"Peak · {weekly_vals[peak_i]}/wk ({peak_mon})"
            if exact and peak_mon
            else (f"Peak · {weekly_vals[peak_i]}/wk" if exact else "Peak Week")
        )
        pw = max(84.0, len(peak_txt) * 5.2 + 18.0)
        px_pill = max(px_l, min(px_r - pw, peak_x - pw / 2.0))
        py_pill = py_t - 28.0

        months = extract_month_markers(weeks, px_l, step, 7.2)
        m_svg = "".join(
            f'<text x="{mx:.1f}" y="{py_b + 17:.1f}" font-family=\'{FONT_MONO}\' font-size="8.6" fill="{INK_MUTED}">{esc(ml)}</text>'
            for mx, ml in months
        )
        chart_svg = f"""
        <line x1="{px_l}" y1="{py_t}" x2="{px_r}" y2="{py_t}" stroke="{BORDER_SOFT}" stroke-width="1" stroke-dasharray="3 4"/>
        <line x1="{px_l}" y1="{mid_y:.1f}" x2="{px_r}" y2="{mid_y:.1f}" stroke="{BORDER_SOFT}" stroke-width="1" stroke-dasharray="3 4"/>
        <line x1="{px_l}" y1="{py_b}" x2="{px_r}" y2="{py_b}" stroke="{BORDER}" stroke-width="1"/>
        <path class="area" d="{area_d}" fill="url(#{uid}-area)"/>
        <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="{FOREST}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
        <path class="spline" d="{line_d}" pathLength="1" fill="none" stroke="url(#{uid}-pulse-line)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
        <g class="peak-ui">
          <line x1="{peak_x:.1f}" y1="{peak_y + 4:.1f}" x2="{peak_x:.1f}" y2="{py_b}" stroke="{FOREST}" stroke-opacity="0.25" stroke-width="1" stroke-dasharray="2 3"/>
          <line x1="{peak_x:.1f}" y1="{py_pill + 19:.1f}" x2="{peak_x:.1f}" y2="{peak_y - 4:.1f}" stroke="{FOREST}" stroke-opacity="0.45" stroke-width="1"/>
          <rect x="{px_pill:.1f}" y="{py_pill:.1f}" width="{pw:.1f}" height="19" rx="9.5" fill="{PAPER}" stroke="{FOREST}" stroke-opacity="0.42" stroke-width="1"/>
          <text x="{px_pill + pw / 2:.1f}" y="{py_pill + 12.5:.1f}" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.4" font-weight="600" fill="{FOREST}">{esc(peak_txt)}</text>
        </g>
        <circle class="peak-ring" cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.2" fill="{FOREST}"/>
        <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="3.6" fill="{PAPER}" stroke="{FOREST}" stroke-width="2.2"/>
        {m_svg}
        """

    left_stats = []
    if active_days > 0:
        left_stats.append(("ACTIVE DAYS", f"{active_days}d"))
    if long_s > 0:
        left_stats.append(("BEST STREAK", f"{long_s}d"))
    if cur_s > 0:
        left_stats.append(("CURRENT", f"{cur_s}d"))
    elif total is not None:
        left_stats.append(("WEEKLY AVG", f"{total / 52:.1f}"))

    left_stat_svg = ""
    if left_stats:
        col_sp = 324.0 / len(left_stats)
        items = []
        for idx, (lbl, val) in enumerate(left_stats):
            sx = 84.0 + idx * col_sp
            items.append(
                f'<text x="{sx:.1f}" y="298" font-family=\'{FONT_MONO}\' font-size="8.6" font-weight="600" letter-spacing="0.8" fill="{INK_MUTED}">{esc(lbl)}</text>'
                f'<text x="{sx:.1f}" y="317" font-family=\'{FONT_SANS}\' font-size="14" font-weight="600" fill="{INK_MAIN}">{esc(val)}</text>'
            )
        left_stat_svg = f'<line x1="84" y1="280" x2="408" y2="280" stroke="{BORDER_SOFT}" stroke-width="1"/>' + "".join(items)

    bar_x, bar_y, bar_w, bar_h = 472.0, 128.0, 324.0, 11.0
    cur_x = bar_x
    segs = []
    lang_rows = []
    if total_lang > 0:
        for i, (name, sz) in enumerate(top_langs):
            sw = (sz / total_lang) * bar_w
            col = lang_color(name, i)
            segs.append(
                f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(sw - (2.2 if i < len(top_langs) - 1 else 0), 3.0):.2f}" height="{bar_h}" fill="{col}"/>'
            )
            cur_x += sw

            pct = (sz / total_lang) * 100.0
            ry = 166 + i * 28
            fw = max(6.0, (pct / 100.0) * bar_w)
            lang_rows.append(
                f'<g class="row-fade" style="animation-delay:{0.18 + i * 0.08:.2f}s">'
                f'<circle cx="477" cy="{ry - 3.8}" r="3.8" fill="{col}"/>'
                f'<text x="489" y="{ry}" font-family=\'{FONT_SANS}\' font-size="12.2" font-weight="600" fill="{INK_MAIN}">{esc(name)}</text>'
                f'<text x="796" y="{ry}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="11" font-weight="600" fill="{col}">{pct:.1f}%</text>'
                f'<rect x="472" y="{ry + 6.5}" width="{bar_w:.0f}" height="4" rx="2" fill="{TRACK}"/>'
                f'<rect class="bar-fill" style="animation-delay:{0.26 + i * 0.10:.2f}s" x="472" y="{ry + 6.5}" width="{fw:.1f}" height="4" rx="2" fill="{col}"/>'
                f'</g>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Contributions and Languages Book Spread">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="26"/></clipPath>
    <clipPath id="{uid}-bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5.5"/></clipPath>
    {editorial_shadow_defs(uid)}
    <linearGradient id="{uid}-page-l" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PAPER}"/>
      <stop offset="92%" stop-color="{PAPER}"/>
      <stop offset="100%" stop-color="#ECE6DA"/>
    </linearGradient>
    <linearGradient id="{uid}-page-r" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#EFE9DE"/>
      <stop offset="8%" stop-color="{PAPER}"/>
      <stop offset="100%" stop-color="{PAPER}"/>
    </linearGradient>
    <linearGradient id="{uid}-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{FOREST}" stop-opacity="0.22"/>
      <stop offset="68%" stop-color="{FOREST_LIGHT}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{FOREST_LIGHT}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-pulse-line" x1="0%" y1="0%" x2="100%" y2="0%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="44%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="50%" stop-color="#8AE0B8" stop-opacity="0.95"/>
      <stop offset="56%" stop-color="#6BB896" stop-opacity="0"/>
      <stop offset="100%" stop-color="#6BB896" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1.2 0;1.4 0" keyTimes="0;1" dur="5.2s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>

  <style>
    {font_css}
    .book-float {{ animation: spreadFloat 6.8s ease-in-out infinite alternate; }}
    .tab-float {{ animation: tabFloat 5.0s ease-in-out infinite alternate; }}
    .orb-a {{ animation: orbA 12s ease-in-out infinite alternate; }}
    .orb-b {{ animation: orbB 14s ease-in-out infinite alternate; }}
    .ribbon-sway {{ transform-box: fill-box; transform-origin: top center; animation: ribSway 5.4s ease-in-out infinite alternate; }}
    .spline {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: drawSpline 1.5s cubic-bezier(0.16, 1, 0.3, 1) 0.20s forwards; }}
    .area {{ opacity: 0; animation: aIn 0.85s ease 0.55s forwards; }}
    .peak-ui {{ opacity: 0; animation: pIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) 1.05s forwards; }}
    .peak-ring {{ transform-box: fill-box; transform-origin: center; animation: pPing 2.8s ease-out 1.4s infinite; }}
    .live-ping {{ transform-box: fill-box; transform-origin: center; animation: pPing 2.6s ease-out infinite; }}
    .row-fade {{ opacity: 0; animation: rIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .bar-fill {{ transform-box: fill-box; transform-origin: left center; animation: barUnfurl 1.0s cubic-bezier(0.16, 1, 0.3, 1) backwards; }}

    @keyframes spreadFloat {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-4.5px); }} }}
    @keyframes tabFloat {{ from {{ transform: translateY(0px); }} to {{ transform: translateY(-5.5px); }} }}
    @keyframes ribSway {{ from {{ transform: rotate(-2.5deg); }} to {{ transform: rotate(2.5deg); }} }}
    @keyframes orbA {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(26px, -14px); }} }}
    @keyframes orbB {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-24px, 14px); }} }}
    @keyframes drawSpline {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes aIn {{ to {{ opacity: 1; }} }}
    @keyframes pIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes rIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes pPing {{ 0% {{ transform: scale(1); opacity: 0.65; }} 100% {{ transform: scale(2.7); opacity: 0; }} }}
    @keyframes barUnfurl {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}

    @media (prefers-reduced-motion: reduce) {{
      .book-float, .tab-float, .orb-a, .orb-b, .peak-ring, .live-ping, .ribbon-sway {{ animation: none; }}
      .spline {{ stroke-dashoffset: 0; animation: none; }}
      .area, .peak-ui, .row-fade {{ opacity: 1; animation: none; }}
      .bar-fill {{ animation: none; transform: none; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="26" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse class="orb-a" cx="150" cy="64" rx="265" ry="165" fill="url(#{uid}-glow-green)"/>
    <ellipse class="orb-b" cx="745" cy="336" rx="275" ry="165" fill="url(#{uid}-glow-sand)"/>
  </g>

  <g class="book-float">
    <g class="ribbon-sway">
      <path d="M 435 344 H 445 V 376 L 440 369 L 435 376 Z" fill="{FOREST}"/>
    </g>

    <rect x="44" y="46" width="792" height="312" rx="14" fill="#EAE3D5" stroke="{BORDER}" stroke-width="1"/>
    <rect x="49" y="41" width="782" height="312" rx="14" fill="{PAPER_ALT}" stroke="{BORDER}" stroke-width="1"/>

    <path d="M 440 36 H 66 A 12 12 0 0 0 54 48 V 336 A 12 12 0 0 0 66 348 H 440 Z" fill="url(#{uid}-page-l)" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>
    <path d="M 440 36 H 814 A 12 12 0 0 1 826 48 V 336 A 12 12 0 0 1 814 348 H 440 Z" fill="url(#{uid}-page-r)" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-shadow)"/>

    <rect x="422" y="36" width="36" height="312" fill="url(#{uid}-spine)"/>
    <line x1="440" y1="36" x2="440" y2="348" stroke="#2B261E" stroke-opacity="0.14" stroke-width="1"/>

    <text x="84" y="66" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" letter-spacing="1.05" fill="{INK_MUTED}">PAGE 01 / CONTRIBUTIONS</text>
    <text x="84" y="96" font-family='{FONT_SERIF}' font-size="22" font-weight="600" letter-spacing="-0.4" fill="{INK_MAIN}">Year in motion.</text>
    <text x="408" y="96" text-anchor="end" font-family='{FONT_MONO}' font-size="9.8" font-weight="600" fill="{FOREST}">{esc(contrib_sub)}</text>
    {chart_svg}
    {left_stat_svg}

    <text x="472" y="66" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" letter-spacing="1.05" fill="{INK_MUTED}">PAGE 02 / LANGUAGES</text>
    <text x="796" y="66" text-anchor="end" font-family='{FONT_MONO}' font-size="9.2" fill="{INK_MUTED}">{esc(basis)}</text>
    <text x="472" y="96" font-family='{FONT_SERIF}' font-size="22" font-weight="600" letter-spacing="-0.4" fill="{INK_MAIN}">Tools of craft.</text>

    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5.5" fill="{TRACK}"/>
    <g clip-path="url(#{uid}-bar)"><g class="bar-fill" style="animation-delay:0.18s">{''.join(segs)}</g></g>
    {''.join(lang_rows)}

    <g class="tab-float">
      <rect x="646" y="16" width="152" height="32" rx="10" fill="{PAPER}" stroke="{BORDER}" stroke-width="1" filter="url(#{uid}-float-shadow)"/>
      <circle class="live-ping" cx="663" cy="32" r="3.4" fill="{FOREST}"/>
      <circle cx="663" cy="32" r="3.0" fill="{FOREST}"/>
      <text x="674" y="35.5" font-family='{FONT_MONO}' font-size="9" font-weight="600" letter-spacing="0.8" fill="{INK_MAIN}">LIVE GITHUB DATA</text>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 5. Editorial Bookplate Trophy Seals (S / A+ / A / B+ Ranks from Live Data)
# ---------------------------------------------------------------------------
def build_trophy_items(data: dict[str, Any]) -> list[tuple[str, str, str, int, str]]:
    contrib = data["contributions"]
    total_c = contrib.get("total") if contrib else None
    long_s = contrib.get("longest_streak") if contrib else None
    repos = data["public_repos"]
    stars = data["total_stars"]
    followers = data["followers"]

    seals: list[tuple[str, str, str, int, str]] = []
    score_parts: list[float] = []

    if total_c is not None:
        g, pct = compute_rank(total_c, [(150, "B+"), (350, "A"), (650, "A+"), (1000, "S"), (1800, "S+")])
        seals.append(("Commits", f"{total_c:,} / 1Y", g, pct, "moss"))
        score_parts.append(min(total_c / 1200.0, 1.0) * 100.0)

    if repos is not None:
        g, pct = compute_rank(repos, [(10, "B+"), (20, "A"), (35, "A+"), (55, "S"), (80, "S+")])
        seals.append(("Repositories", f"{repos} public", g, pct, "slate"))
        score_parts.append(min(repos / 50.0, 1.0) * 100.0)

    if long_s is not None and long_s > 0:
        g, pct = compute_rank(long_s, [(7, "B+"), (14, "A"), (21, "A+"), (35, "S"), (60, "S+")])
        seals.append(("Consistency", f"{long_s}d streak", g, pct, "terracotta"))
        score_parts.append(min(long_s / 35.0, 1.0) * 100.0)

    if stars is not None or followers is not None:
        reach = (stars or 0) + (followers or 0)
        sub_parts = []
        if stars is not None and stars > 0:
            sub_parts.append(f"{stars} ★")
        if followers is not None and followers > 0:
            sub_parts.append(f"{followers} fol")
        if sub_parts:
            g, pct = compute_rank(reach, [(15, "B+"), (35, "A"), (65, "A+"), (110, "S"), (180, "S+")])
            seals.append(("Community", " · ".join(sub_parts), g, pct, "ochre"))
            score_parts.append(min(reach / 110.0, 1.0) * 100.0)

    if len(score_parts) >= 2:
        avg_score = sum(score_parts) / len(score_parts)
        og, opct = compute_rank(avg_score, [(32, "B+"), (50, "A"), (68, "A+"), (84, "S"), (95, "S+")])
        seals.insert(0, ("Overall Rank", "Folio Grade", og, opct, "forest"))

    return seals


def render_trophies(data: dict[str, Any], embedder: FontEmbedder, mobile: bool = False) -> str | None:
    seals = build_trophy_items(data)
    if not seals:
        return None

    uid = "trp-m" if mobile else "trp-d"
    n = len(seals)
    corpus = "HONORS & DISTINCTIONS LIVE GITHUB RANKS " + " ".join(f"{s[0]} {s[1]} {s[2]}" for s in seals)
    font_css = embedder.css(corpus)

    if mobile:
        w = 480
        tw, th = 138, 166
        positions: list[tuple[float, float]] = []
        top_n = min(3, n)
        top_row_w = top_n * tw + (top_n - 1) * 12
        top_x0 = (w - top_row_w) / 2.0
        for i in range(top_n):
            positions.append((top_x0 + i * (tw + 12), 54))
        bot_n = max(0, n - 3)
        if bot_n > 0:
            bot_row_w = bot_n * tw + (bot_n - 1) * 14
            bot_x0 = (w - bot_row_w) / 2.0
            for i in range(bot_n):
                positions.append((bot_x0 + i * (tw + 14), 232))
        h = 420 if bot_n > 0 else 242
    else:
        w, h = 880, 254
        tw, th, gap = 156, 178, 12
        row_w = n * tw + (n - 1) * gap
        start_x = (w - row_w) / 2.0
        positions = [(start_x + i * (tw + gap), 54) for i in range(n)]

    extra_defs = []
    tiles_svg = []
    for i, ((title, sub, grade, pct, style_key), (tx, ty)) in enumerate(zip(seals, positions)):
        c_main, c_dark, c_arc, c_rib = SEAL_STYLES[style_key]
        cx = tx + tw / 2.0
        cy = ty + (57 if mobile else 62)
        r_out = 33 if mobile else 36
        r_in = 30.8 if mobile else 33.5
        r_arc = 27.5 if mobile else 30.0
        r_disc = 24.5 if mobile else 26.8
        target_off = 100 - pct
        delay = 0.14 + i * 0.09

        extra_defs.append(
            f"""
            <linearGradient id="{uid}-en-{i}" x1="15%" y1="0%" x2="85%" y2="100%">
              <stop offset="0%" stop-color="{c_main}"/>
              <stop offset="100%" stop-color="{c_dark}"/>
            </linearGradient>
            <linearGradient id="{uid}-sh-{i}" x1="0%" y1="0%" x2="100%" y2="100%" gradientUnits="objectBoundingBox">
              <stop offset="0%" stop-color="#FFF7E2" stop-opacity="0"/>
              <stop offset="44%" stop-color="#FFF7E2" stop-opacity="0"/>
              <stop offset="50%" stop-color="#FFF7E2" stop-opacity="0.34"/>
              <stop offset="56%" stop-color="#FFF7E2" stop-opacity="0"/>
              <stop offset="100%" stop-color="#FFF7E2" stop-opacity="0"/>
              <animateTransform attributeName="gradientTransform" type="translate"
                                values="-1.4 0;1.6 0;1.6 0" keyTimes="0;0.26;1"
                                dur="8.5s" begin="{i * 0.65:.2f}s" repeatCount="indefinite"/>
            </linearGradient>
            <clipPath id="{uid}-sc-{i}">
              <polygon points="{scalloped_seal_pts(cx, cy, r_out, r_in, 16)}"/>
            </clipPath>
            """
        )

        rib_y1 = cy + r_disc - 4
        rib_y2 = cy + r_out + 12
        ribbons = (
            f'<g opacity="0.88">'
            f'<path d="M {cx - 12:.1f} {rib_y1:.1f} L {cx - 18:.1f} {rib_y2:.1f} L {cx - 11:.1f} {rib_y2 - 4:.1f} L {cx - 4:.1f} {rib_y2:.1f} L {cx - 2:.1f} {rib_y1:.1f} Z" fill="{c_rib}"/>'
            f'<path d="M {cx + 2:.1f} {rib_y1:.1f} L {cx + 4:.1f} {rib_y2:.1f} L {cx + 11:.1f} {rib_y2 - 4:.1f} L {cx + 18:.1f} {rib_y2:.1f} L {cx + 12:.1f} {rib_y1:.1f} Z" fill="{c_rib}"/>'
            f'</g>'
        )

        title_y = ty + (130 if mobile else 138)
        sub_y = ty + (149 if mobile else 158)

        tiles_svg.append(
            f"""
            <g class="seal-tile" style="animation-delay:{delay:.2f}s">
              <rect x="{tx:.1f}" y="{ty:.1f}" width="{tw}" height="{th}" rx="15" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
              <rect x="{tx + 1:.1f}" y="{ty + 1:.1f}" width="{tw - 2}" height="{th - 2}" rx="14" fill="none" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="1"/>
              <circle cx="{tx + 13:.1f}" cy="{ty + 13:.1f}" r="1.6" fill="{GOLD_FOIL}" opacity="0.85"/>
              <circle cx="{tx + tw - 13:.1f}" cy="{ty + 13:.1f}" r="1.6" fill="{GOLD_FOIL}" opacity="0.85"/>

              <ellipse cx="{cx:.1f}" cy="{cy + r_out + 6:.1f}" rx="{r_out * 0.62:.1f}" ry="4" fill="#2B261E" opacity="0.09"/>
              {ribbons}

              <polygon points="{scalloped_seal_pts(cx, cy, r_out, r_in, 16)}" fill="url(#{uid}-gold)" stroke="#B78C4F" stroke-opacity="0.55" stroke-width="0.9"/>

              <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_arc:.1f}" fill="none" stroke="{PAPER_ALT}" stroke-opacity="0.55" stroke-width="2.6"/>
              <circle class="arc-draw" style="animation-delay:{delay + 0.14:.2f}s"
                      cx="{cx:.1f}" cy="{cy:.1f}" r="{r_arc:.1f}" pathLength="100" fill="none"
                      stroke="{c_arc}" stroke-width="2.8" stroke-linecap="round"
                      stroke-dasharray="100" stroke-dashoffset="{target_off}"
                      transform="rotate(-90 {cx:.1f} {cy:.1f})"/>

              <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_disc:.1f}" fill="url(#{uid}-en-{i})"/>
              <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_disc - 3.2:.1f}" fill="none" stroke="{GOLD_FOIL}" stroke-opacity="0.45" stroke-width="0.9"/>

              <text x="{cx:.1f}" y="{cy + 7.2:.1f}" text-anchor="middle" font-family='{FONT_SERIF}' font-size="{19.5 if mobile else 21}" font-weight="700" letter-spacing="-0.4" fill="#FAF7F0">{esc(grade)}</text>

              <g clip-path="url(#{uid}-sc-{i})">
                <rect x="{cx - r_out:.1f}" y="{cy - r_out:.1f}" width="{r_out * 2}" height="{r_out * 2}" fill="url(#{uid}-sh-{i})"/>
              </g>

              <text x="{cx:.1f}" y="{title_y}" text-anchor="middle" font-family='{FONT_SERIF}' font-size="{13 if mobile else 14}" font-weight="600" fill="{INK_MAIN}">{esc(title)}</text>
              <text x="{cx:.1f}" y="{sub_y}" text-anchor="middle" font-family='{FONT_MONO}' font-size="{9.1 if mobile else 9.6}" fill="{INK_MUTED}">{esc(sub)}</text>
            </g>
            """
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Honors and Achievement Seals">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{24 if mobile else 26}"/></clipPath>
    {editorial_shadow_defs(uid)}
    <linearGradient id="{uid}-gold" x1="12%" y1="0%" x2="88%" y2="100%">
      <stop offset="0%" stop-color="#F7EAD0"/>
      <stop offset="45%" stop-color="{GOLD_FOIL}"/>
      <stop offset="100%" stop-color="#B98E52"/>
    </linearGradient>
    {''.join(extra_defs)}
  </defs>

  <style>
    {font_css}
    .orb-a {{ animation: tOrb 13s ease-in-out infinite alternate; }}
    .seal-tile {{ opacity: 0; animation: sealIn 0.72s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .arc-draw {{ animation: arcFill 1.25s cubic-bezier(0.16, 1, 0.3, 1) backwards; }}
    @keyframes tOrb {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-24px, 12px); }} }}
    @keyframes sealIn {{ from {{ opacity: 0; transform: translateY(8px) scale(0.98); }} to {{ opacity: 1; transform: translateY(0) scale(1); }} }}
    @keyframes arcFill {{ from {{ stroke-dashoffset: 100; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .orb-a, .arc-draw {{ animation: none; }}
      .seal-tile {{ opacity: 1; animation: none; transform: none; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{24 if mobile else 26}" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse class="orb-a" cx="{w - 140}" cy="34" rx="260" ry="130" fill="url(#{uid}-glow-green)"/>
    <ellipse cx="140" cy="{h - 18}" rx="250" ry="125" fill="url(#{uid}-glow-sand)"/>
  </g>

  <text x="26" y="34" font-family='{FONT_MONO}' font-size="9.8" font-weight="600" letter-spacing="1.15" fill="{INK_MUTED}">HONORS &amp; DISTINCTIONS</text>
  <text x="{w - 26}" y="34" text-anchor="end" font-family='{FONT_MONO}' font-size="9.5" font-weight="600" fill="{FOREST}">LIVE GITHUB RANKS</text>
  {''.join(tiles_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 6. Core Stack Editorial Sheet & Animated Colophon Footer (No Timestamps)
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
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="334" viewBox="0 0 480 334" role="img" aria-label="Core Technology Stack">
  <style>
    {font_css}
    .in {{ opacity: 0; animation: sIn 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    @keyframes sIn {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} }}
  </style>
  <rect x="0.5" y="0.5" width="479" height="333" rx="22" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g class="in" style="animation-delay:0.08s">
    <rect x="16" y="16" width="448" height="92" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="34" y="44" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{FOREST}">01 / LANGUAGES</text>
    <text x="34" y="76" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{INK_MAIN}">Python · C · Java · JavaScript · TypeScript · SQL</text>
  </g>
  <g class="in" style="animation-delay:0.16s">
    <rect x="16" y="120" width="448" height="92" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="34" y="148" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{FOREST}">02 / AI &amp; ML</text>
    <text x="34" y="180" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{INK_MAIN}">YOLOv8 · ONNX · OpenCV · NumPy · Pandas · Scikit-learn</text>
  </g>
  <g class="in" style="animation-delay:0.24s">
    <rect x="16" y="224" width="448" height="92" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="34" y="252" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.0" fill="{FOREST}">03 / WEB &amp; TOOLS</text>
    <text x="34" y="284" font-family='{FONT_SANS}' font-size="14" font-weight="500" fill="{INK_MAIN}">FastAPI · HTML5 · CSS3 · Git · Linux · Figma</text>
  </g>
</svg>
"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="178" viewBox="0 0 880 178" role="img" aria-label="Core Technology Stack">
  <defs>
    <clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="879" height="177" rx="22"/></clipPath>
    {editorial_shadow_defs(uid)}
  </defs>
  <style>
    {font_css}
    .in {{ opacity: 0; animation: sIn 0.72s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .orb {{ animation: sOrb 12s ease-in-out infinite alternate; }}
    @keyframes sIn {{ from {{ opacity: 0; transform: translateY(7px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes sOrb {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(34px, -10px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .in {{ opacity: 1; animation: none; }} .orb {{ animation: none; }} }}
  </style>
  <rect x="0.5" y="0.5" width="879" height="177" rx="22" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#{uid}-clip)">
    <ellipse class="orb" cx="200" cy="24" rx="220" ry="110" fill="url(#{uid}-glow-green)"/>
    <ellipse cx="720" cy="160" rx="210" ry="100" fill="url(#{uid}-glow-sand)"/>
  </g>
  <g class="in" style="animation-delay:0.10s">
    <rect x="18" y="18" width="272" height="142" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="36" y="46" font-family='{FONT_MONO}' font-size="10" font-weight="600" letter-spacing="1.0" fill="{FOREST}">01 / LANGUAGES</text>
    <text x="36" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{INK_MAIN}">Python · C · Java</text>
    <text x="36" y="109" font-family='{FONT_SANS}' font-size="13.5" fill="{INK_SEC}">JavaScript · TypeScript · SQL</text>
    <text x="36" y="139" font-family='{FONT_MONO}' font-size="9.8" fill="{INK_MUTED}">Core programming &amp; DSA</text>
  </g>
  <g class="in" style="animation-delay:0.20s">
    <rect x="304" y="18" width="272" height="142" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="322" y="46" font-family='{FONT_MONO}' font-size="10" font-weight="600" letter-spacing="1.0" fill="{FOREST}">02 / AI &amp; ML</text>
    <text x="322" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{INK_MAIN}">YOLOv8 · ONNX · OpenCV</text>
    <text x="322" y="109" font-family='{FONT_SANS}' font-size="13.5" fill="{INK_SEC}">NumPy · Pandas · Scikit-learn</text>
    <text x="322" y="139" font-family='{FONT_MONO}' font-size="9.8" fill="{INK_MUTED}">Models, data &amp; analysis</text>
  </g>
  <g class="in" style="animation-delay:0.30s">
    <rect x="590" y="18" width="272" height="142" rx="14" fill="{PAPER}" stroke="{BORDER}" stroke-width="1"/>
    <text x="608" y="46" font-family='{FONT_MONO}' font-size="10" font-weight="600" letter-spacing="1.0" fill="{FOREST}">03 / WEB &amp; TOOLS</text>
    <text x="608" y="84" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{INK_MAIN}">FastAPI · HTML5 · CSS3</text>
    <text x="608" y="109" font-family='{FONT_SANS}' font-size="13.5" fill="{INK_SEC}">Git &amp; GitHub · Linux · Figma</text>
    <text x="608" y="139" font-family='{FONT_MONO}' font-size="9.8" fill="{INK_MUTED}">Backend, web &amp; workflow</text>
  </g>
</svg>
"""


def render_footer(embedder: FontEmbedder) -> str:
    font_css = embedder.css("Made for the things I am building towards. Kazi Mustafijur Rahaman · Kolkata, India")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="60" viewBox="0 0 880 60" role="img" aria-label="Kazi Mustafijur Rahaman — Kolkata, India">
  <defs>
    <clipPath id="ftr-clip"><rect x="0.5" y="0.5" width="879" height="59" rx="16"/></clipPath>
    <linearGradient id="ftr-glide" x1="0%" y1="0%" x2="100%" y2="0%" gradientUnits="objectBoundingBox">
      <stop offset="0%" stop-color="{FOREST}" stop-opacity="0"/>
      <stop offset="44%" stop-color="{FOREST}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{FOREST}" stop-opacity="0.55"/>
      <stop offset="56%" stop-color="{WARM_GOLD}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{WARM_GOLD}" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1.2 0;1.4 0" keyTimes="0;1" dur="7.5s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <style>{font_css}</style>
  <rect x="0.5" y="0.5" width="879" height="59" rx="16" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1"/>
  <g clip-path="url(#ftr-clip)">
    <rect x="0" y="1" width="880" height="1.6" fill="url(#ftr-glide)"/>
  </g>
  <text x="26" y="34.5" font-family='{FONT_SERIF}' font-size="14.5" font-style="italic" fill="{FOREST}">Made for the things I am building towards.</text>
  <text x="854" y="34.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{INK_MUTED}">Kazi Mustafijur Rahaman · Kolkata, India</text>
</svg>
"""


# ---------------------------------------------------------------------------
# Sync README Telemetry Block (Stats Book + Trophy Seals)
# ---------------------------------------------------------------------------
def sync_readme_telemetry(has_book: bool, has_trophies: bool) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    parts: list[str] = []

    if has_book:
        parts.append(
            "<br />\n\n"
            "### Contributions &amp; Languages\n\n"
            '<div align="center">\n'
            "  <picture>\n"
            '    <source media="(max-width: 600px)" srcset="./assets/stats-book-mobile.svg" />\n'
            '    <img alt="Open Book Spread — 52-Week GitHub Contributions and Repository Language Breakdown" src="./assets/stats-book.svg" width="100%" />\n'
            "  </picture>\n"
            "</div>"
        )

    if has_trophies:
        parts.append(
            "<br />\n\n"
            "### Honors &amp; Distinctions\n\n"
            '<div align="center">\n'
            "  <picture>\n"
            '    <source media="(max-width: 600px)" srcset="./assets/trophies-mobile.svg" />\n'
            '    <img alt="GitHub Honors and Achievement Seals" src="./assets/trophies.svg" width="100%" />\n'
            "  </picture>\n"
            "</div>"
        )

    inner = "\n\n".join(parts)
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

    book_d = render_stats_book(data, embedder, mobile=False)
    book_m = render_stats_book(data, embedder, mobile=True)
    has_book = bool(book_d and book_m)
    if has_book:
        (OUTPUT_DIR / "stats-book.svg").write_text(book_d, encoding="utf-8")
        (OUTPUT_DIR / "stats-book-mobile.svg").write_text(book_m, encoding="utf-8")

    trp_d = render_trophies(data, embedder, mobile=False)
    trp_m = render_trophies(data, embedder, mobile=True)
    has_trophies = bool(trp_d and trp_m)
    if has_trophies:
        (OUTPUT_DIR / "trophies.svg").write_text(trp_d, encoding="utf-8")
        (OUTPUT_DIR / "trophies-mobile.svg").write_text(trp_m, encoding="utf-8")

    sync_readme_telemetry(has_book=has_book, has_trophies=has_trophies)
    total_c = data["contributions"]["total"] if data["contributions"] else None
    print(f"[ok] Built Editorial Book v5 SVGs (contributions={total_c}, book={has_book}, trophies={has_trophies}, fonts={len(embedder.raw_fonts)}/4)")


if __name__ == "__main__":
    main()