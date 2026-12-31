"""Build dual-theme (Light + Dark) monochrome animated SVGs for Dhyanesh2603.

Generates cohesive Light (architectural paper/carbon) and Dark (obsidian
graphite) variants into assets/studio/light/ and assets/studio/dark/ so
GitHub's native <picture> theme switcher adapts seamlessly in both modes.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen
from xml.etree.ElementTree import fromstring

OWNER = "Dhyanesh2603"
ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = ROOT / "assets" / "studio"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'SF Pro Display', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SF Mono', ui-monospace, Consolas, monospace"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg_hero_a": "#0B0D10",
        "bg_hero_b": "#11151B",
        "bg_card": "#101318",
        "bg_stage": "#0C0F13",
        "bg_tile": "#13171E",
        "bg_console": "#0D1015",
        "bg_pill": "#14181F",
        "bg_bar": "#151921",
        "border": "#22272F",
        "border_hi": "#343C48",
        "border_soft": "#1E232B",
        "grid_dot": "#2A303A",
        "rule": "#1B2028",
        "grid_line": "#181C23",
        "axis_line": "#282F3A",
        "win_dot": "#2E3540",
        "ink": "#F3F5F7",
        "ink_sub": "#9AA3B0",
        "ink_mute": "#636C79",
        "icon_fill": "#D5DCE5",
        "accent": "#D4B483",
        "sheen": "#FFFFFF",
        "sheen_op": "0.05",
        "scan_op": "0.06",
        "line_stroke": "#475160",
        "line_soft": "#363E4B",
        "node_stroke": "#485260",
        "node_dim": "#323945",
        "node_anim_a": "#343C48",
        "node_anim_b": "#7A8596",
        "blast_a1": "#3E4652",
        "blast_a2": "#323945",
        "blast_a3": "#2A313C",
        "eq_1": "#636C79",
        "eq_2": "#9AA3B0",
        "eq_4": "#D5DCE5",
        "eq_5": "#7D8694",
        "bar_1": "#464F5D",
        "bar_2": "#6E7887",
        "bar_3": "#9AA3B0",
        "bar_4": "#B8C0CC",
        "bar_5": "#E5E9F0",
        "bar_zero": "#1B2028",
        "vel_hi": "#B8C0CC",
        "vel_mid": "#485260",
        "lang_1": "#E2E7EE",
        "lang_2": "#A1AAB6",
        "lang_3": "#707987",
        "lang_4": "#4A525E",
        "lang_5": "#303742",
        "mat_0": "#161A21",
        "mat_1": "#2D3440",
        "mat_2": "#555F6E",
        "mat_3": "#9BA4B2",
        "snake_2": "#B8C0CC",
        "snake_3": "#858F9E",
        "snake_4": "#5C6573",
        "snake_5": "#3D4450",
        "wave_1": "#2C333F",
    },
    "light": {
        "bg_hero_a": "#FFFFFF",
        "bg_hero_b": "#F6F8FA",
        "bg_card": "#FFFFFF",
        "bg_stage": "#F6F8FA",
        "bg_tile": "#F6F8FA",
        "bg_console": "#F6F8FA",
        "bg_pill": "#F3F5F8",
        "bg_bar": "#EEF1F5",
        "border": "#D0D7DE",
        "border_hi": "#9AA4B2",
        "border_soft": "#E1E6EC",
        "grid_dot": "#D0D7DE",
        "rule": "#E5E9EF",
        "grid_line": "#E6EBF1",
        "axis_line": "#CBD2DA",
        "win_dot": "#C4CCD5",
        "ink": "#111827",
        "ink_sub": "#4B5563",
        "ink_mute": "#6E7781",
        "icon_fill": "#1F2937",
        "accent": "#9A6B2F",
        "sheen": "#111827",
        "sheen_op": "0.035",
        "scan_op": "0.07",
        "line_stroke": "#9AA4B2",
        "line_soft": "#BCC4CF",
        "node_stroke": "#8C96A5",
        "node_dim": "#C5CDD7",
        "node_anim_a": "#BCC4CF",
        "node_anim_b": "#4B5563",
        "blast_a1": "#B8C1CC",
        "blast_a2": "#C5CDD7",
        "blast_a3": "#D0D7DE",
        "eq_1": "#9AA4B2",
        "eq_2": "#6E7781",
        "eq_4": "#1F2937",
        "eq_5": "#4B5563",
        "bar_1": "#BCC4CF",
        "bar_2": "#8C96A5",
        "bar_3": "#646E7C",
        "bar_4": "#3E4652",
        "bar_5": "#1F2937",
        "bar_zero": "#EAEEF2",
        "vel_hi": "#374151",
        "vel_mid": "#9AA4B2",
        "lang_1": "#1F2937",
        "lang_2": "#4B5563",
        "lang_3": "#7C8694",
        "lang_4": "#AEB7C4",
        "lang_5": "#D0D7DE",
        "mat_0": "#EBEDF0",
        "mat_1": "#D0D7DE",
        "mat_2": "#9AA3B0",
        "mat_3": "#4B5563",
        "snake_2": "#4B5563",
        "snake_3": "#6E7781",
        "snake_4": "#9AA4B2",
        "snake_5": "#C4CCD5",
        "wave_1": "#D0D7DE",
    },
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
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
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        name
        stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
"""


def save_svg(theme_name: str, filename: str, svg: str) -> Path:
    dest_dir = OUT_ROOT / theme_name
    dest_dir.mkdir(parents=True, exist_ok=True)
    fromstring(svg)
    dest = dest_dir / filename
    dest.write_text(svg.strip() + "\n", encoding="utf-8")
    return dest


def fetch_telemetry(cache_file: Path | None = None) -> dict:
    if cache_file and cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8-sig"))["data"]["user"]

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": OWNER}}).encode("utf-8")
        req = Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "Dhyanesh2603-Profile-Studio",
            },
            method="POST",
        )
        with urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["data"]["user"]

    raw = subprocess.check_output(
        ["gh", "api", "graphql", "-F", f"login={OWNER}", "-f", f"query={GRAPHQL_QUERY}"],
        text=True,
    )
    return json.loads(raw)["data"]["user"]


def load_brand_icons() -> dict[str, dict[str, str]]:
    """Load official Simple-Icons vector paths from assets/stack/*.svg."""
    icons: dict[str, dict[str, str]] = {}
    stack_dir = ROOT / "assets" / "stack"
    if stack_dir.exists():
        for svg_file in sorted(stack_dir.glob("*.svg")):
            content = svg_file.read_text(encoding="utf-8")
            for color, path_d, name in re.findall(
                r'fill="([^"]+)"><path d="([^"]+)".*?<text[^>]*>([^<]+)</text>',
                content,
            ):
                icons[name] = {"color": color, "path": path_d}
    return icons


# ---------------------------------------------------------------------------
# 1. ARCHITECTURAL HERO BANNER (1120 x 284) — Clean Editorial + Minimal Console
# ---------------------------------------------------------------------------
def build_hero(stats: dict, t: dict[str, str]) -> str:
    total_contribs = stats["total_contribs"]
    public_repos = stats["public_repos"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="284" viewBox="0 0 1120 284" fill="none">
  <title>Dhyanesh S — Systems, Tooling &amp; Interactive Web Engineering</title>
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1120" y2="284" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg_hero_a']}"/>
      <stop offset="100%" stop-color="{t['bg_hero_b']}"/>
    </linearGradient>
    <pattern id="dotGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.9" fill="{t['grid_dot']}" fill-opacity="0.7"/>
    </pattern>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="1118" height="282" rx="14"/>
    </clipPath>
  </defs>
  <style>
    .title {{ font-family: {SANS}; font-size: 48px; font-weight: 700; letter-spacing: -1.4px; fill: {t['ink']}; }}
    .sub {{ font-family: {SANS}; font-size: 15.5px; font-weight: 400; fill: {t['ink_sub']}; }}
    .pill-txt {{ font-family: {MONO}; font-size: 10px; font-weight: 600; letter-spacing: 0.9px; fill: {t['ink_sub']}; }}
    .role {{ font-family: {MONO}; font-size: 13px; font-weight: 600; letter-spacing: 0.4px; fill: {t['ink']}; opacity: 0; }}
    .term-head {{ font-family: {MONO}; font-size: 10.5px; fill: {t['ink_mute']}; }}
    .term-line {{ font-family: {MONO}; font-size: 11.5px; fill: {t['ink_sub']}; }}
    .term-hi {{ fill: {t['ink']}; font-weight: 600; }}
    .term-dim {{ fill: {t['ink_mute']}; }}
    .term-acc {{ fill: {t['accent']}; font-weight: 600; }}

    @keyframes softPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .beacon {{ animation: softPulse 2.4s ease-in-out infinite; }}

    @keyframes roleCycle {{
      0%, 21% {{ opacity: 1; transform: translateY(0px); }}
      24%, 96% {{ opacity: 0; transform: translateY(-5px); }}
      98% {{ opacity: 0; transform: translateY(5px); }}
      100% {{ opacity: 1; transform: translateY(0px); }}
    }}
    .r1 {{ animation: roleCycle 12s ease-in-out infinite 0s; }}
    .r2 {{ animation: roleCycle 12s ease-in-out infinite -9s; }}
    .r3 {{ animation: roleCycle 12s ease-in-out infinite -6s; }}
    .r4 {{ animation: roleCycle 12s ease-in-out infinite -3s; }}

    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  </style>

  <g clip-path="url(#heroClip)">
    <rect x="0" y="0" width="1120" height="284" fill="url(#bgGrad)"/>
    <rect x="0" y="0" width="1120" height="284" fill="url(#dotGrid)"/>

    <line x1="0" y1="248" x2="1120" y2="248" stroke="{t['rule']}" stroke-width="1"/>
    <line x1="636" y1="0" x2="636" y2="248" stroke="{t['rule']}" stroke-width="1"/>

    <!-- LEFT COLUMN -->
    <g transform="translate(44, 30)">
      <rect x="0" y="0" width="314" height="25" rx="12.5" fill="{t['bg_pill']}" stroke="{t['border']}" stroke-width="1"/>
      <circle cx="15" cy="12.5" r="3.2" fill="{t['accent']}" class="beacon"/>
      <text x="27" y="16" class="pill-txt">OPEN TO INTERNSHIPS &amp; COLLABORATION</text>
    </g>

    <text x="44" y="114" class="title">Dhyanesh S</text>

    <g transform="translate(44, 132)">
      <rect x="0" y="0" width="436" height="32" rx="7" fill="{t['bg_tile']}" stroke="{t['border']}" stroke-width="1"/>
      <text x="14" y="20.5" font-family="{MONO}" font-size="12" font-weight="700" fill="{t['accent']}">/</text>
      <text x="29" y="20.5" class="role r1">SYSTEMS &amp; CAUSAL STORAGE ARCHITECT</text>
      <text x="29" y="20.5" class="role r2">CODE INTELLIGENCE &amp; AST TOOLING</text>
      <text x="29" y="20.5" class="role r3">FULL-STACK &amp; BROWSER DESKTOP OS</text>
      <text x="29" y="20.5" class="role r4">DATA PIPELINES &amp; WORKFLOW AUTOMATION</text>
      <rect x="417" y="8" width="6" height="16" rx="1" fill="{t['accent']}" class="cursor"/>
    </g>

    <text x="44" y="194" class="sub">Engineering storage engines, static code-intelligence graphs,</text>
    <text x="44" y="216" class="sub">and high-framerate interactive developer tools from scratch.</text>

    <!-- RIGHT COLUMN: Minimal Monochrome Console -->
    <g transform="translate(664, 30)">
      <rect x="0" y="0" width="416" height="190" rx="10" fill="{t['bg_console']}" stroke="{t['border']}" stroke-width="1.2"/>
      <line x1="0" y1="30" x2="416" y2="30" stroke="{t['border']}" stroke-width="1"/>
      <circle cx="16" cy="15" r="3.2" fill="{t['win_dot']}"/>
      <circle cx="28" cy="15" r="3.2" fill="{t['win_dot']}"/>
      <circle cx="40" cy="15" r="3.2" fill="{t['win_dot']}"/>
      <text x="208" y="18.5" text-anchor="middle" class="term-head">dhyanesh — profile</text>
      <circle cx="398" cy="15" r="2.8" fill="{t['accent']}" class="beacon"/>

      <g transform="translate(20, 56)">
        <text x="0" y="0" class="term-line"><tspan class="term-acc">$</tspan> <tspan class="term-hi">whoami</tspan> <tspan class="term-dim">--summary</tspan></text>
        <text x="0" y="24" class="term-line"><tspan class="term-dim">school  </tspan><tspan class="term-hi">CS · VIT Vellore</tspan></text>
        <text x="0" y="46" class="term-line"><tspan class="term-dim">work    </tspan>MAA Business Solutions</text>
        <text x="0" y="68" class="term-line"><tspan class="term-dim">stack   </tspan><tspan class="term-hi">Rust · Python · TypeScript · React 19</tspan></text>
        <text x="0" y="90" class="term-line"><tspan class="term-dim">focus   </tspan>Storage Engines · AST Graphs · Web OS</text>
        <text x="0" y="114" class="term-line"><tspan class="term-dim">output  </tspan><tspan class="term-acc">{total_contribs}</tspan> contribs/yr · <tspan class="term-hi">{public_repos}</tspan> public repos <tspan fill="{t['accent']}" class="cursor">_</tspan></text>
      </g>
    </g>

    <text x="44" y="269" font-family="{MONO}" font-size="10" fill="{t['ink_mute']}" letter-spacing="0.8">GITHUB.COM/DHYANESH2603</text>
    <text x="1080" y="269" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t['ink_mute']}" letter-spacing="0.8">UTC+5:30 · BUILDING FROM FIRST PRINCIPLES</text>
  </g>

  <rect x="1" y="1" width="1118" height="282" rx="14" stroke="{t['border']}" stroke-width="1.2" fill="none"/>
</svg>"""


# ---------------------------------------------------------------------------
# 2. MINIMAL MONOCHROME ACTION DOCK BUTTONS (5 x 212x46)
# ---------------------------------------------------------------------------
def build_action_button(label: str, sub: str, icon_svg: str, t: dict[str, str], primary: bool = False) -> str:
    stroke = t["border_hi"] if primary else t["border"]
    arrow_col = t["accent"] if primary else t["ink_sub"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="212" height="46" viewBox="0 0 212 46" fill="none">
  <title>{escape(label)} — {escape(sub)}</title>
  <defs>
    <linearGradient id="sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="{t['sheen_op']}"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <animate attributeName="x1" values="-120%;220%" dur="6s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="-20%;320%" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="bclip"><rect x="1" y="1" width="210" height="44" rx="9"/></clipPath>
  </defs>
  <g clip-path="url(#bclip)">
    <rect x="1" y="1" width="210" height="44" rx="9" fill="{t['bg_card']}"/>
    <rect x="1" y="1" width="210" height="44" rx="9" fill="url(#sheen)"/>
    <g transform="translate(15, 11)">{icon_svg}</g>
    <text x="46" y="20" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{t['ink']}">{escape(label)}</text>
    <text x="46" y="34.5" font-family="{MONO}" font-size="9.5" fill="{t['ink_mute']}">{escape(sub)}</text>
    <text x="194" y="28" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="600" fill="{arrow_col}">↗</text>
  </g>
  <rect x="1" y="1" width="210" height="44" rx="9" stroke="{stroke}" stroke-width="1.1" fill="none"/>
</svg>"""


# ---------------------------------------------------------------------------
# 3. SIX ARCHITECTURAL PROJECT CARDS (548 x 240 each)
# ---------------------------------------------------------------------------
def wrap_project_card(
    title: str,
    tag: str,
    desc1: str,
    desc2: str,
    pills: list[str],
    cta: str,
    stage_svg: str,
    t: dict[str, str],
    extra_defs: str = "",
    extra_css: str = "",
    live: bool = False,
) -> str:
    pill_nodes = []
    px = 24
    for p in pills:
        w = max(50, len(p) * 7.0 + 18)
        pill_nodes.append(
            f'<rect x="{px:.0f}" y="156" width="{w:.0f}" height="22" rx="5" fill="{t["bg_tile"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{px + w/2:.1f}" y="170.5" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="500" fill="{t["ink_sub"]}">{escape(p)}</text>'
        )
        px += w + 7

    tag_dot = t["accent"] if live else t["ink_mute"]
    cta_col = t["accent"] if live else t["ink"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="548" height="240" viewBox="0 0 548 240" fill="none">
  <title>{escape(title)} — {escape(tag)}</title>
  <defs>
    <clipPath id="cardClip"><rect x="1" y="1" width="546" height="238" rx="12"/></clipPath>
    {extra_defs}
  </defs>
  <style>
    .ctitle {{ font-family: {SANS}; font-size: 24px; font-weight: 700; letter-spacing: -0.5px; fill: {t['ink']}; }}
    .cdesc {{ font-family: {SANS}; font-size: 13.5px; fill: {t['ink_sub']}; }}
    .ctag {{ font-family: {MONO}; font-size: 9.5px; font-weight: 600; letter-spacing: 0.9px; fill: {t['ink_sub']}; }}
    .ccta {{ font-family: {MONO}; font-size: 10.5px; font-weight: 600; letter-spacing: 0.6px; fill: {cta_col}; }}
    {extra_css}
  </style>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="548" height="240" fill="{t['bg_card']}"/>

    <g>
      <circle cx="28" cy="34" r="3" fill="{tag_dot}"/>
      <text x="38" y="37.5" class="ctag">{escape(tag)}</text>

      <text x="24" y="80" class="ctitle">{escape(title)}</text>
      <text x="24" y="110" class="cdesc">{escape(desc1)}</text>
      <text x="24" y="131" class="cdesc">{escape(desc2)}</text>

      {"".join(pill_nodes)}

      <text x="24" y="212" class="ccta">{escape(cta)}</text>
    </g>

    <g transform="translate(304, 22)">
      <rect x="0" y="0" width="220" height="196" rx="9" fill="{t['bg_stage']}" stroke="{t['border_soft']}" stroke-width="1"/>
      {stage_svg}
    </g>
  </g>
  <rect x="1" y="1" width="546" height="238" rx="12" stroke="{t['border']}" stroke-width="1.1" fill="none"/>
</svg>"""


def build_card_axiom(t: dict[str, str]) -> str:
    extra_defs = """
    <path id="axSup" d="M 38 66 L 108 66 L 178 66"/>
    <path id="axCau" d="M 38 134 C 76 134, 82 66, 108 66 C 140 66, 145 134, 178 134"/>
    """
    extra_css = f"""
    @keyframes axPulse {{ 0%,100% {{ stroke: {t['node_anim_a']}; }} 50% {{ stroke: {t['node_anim_b']}; }} }}
    .axn {{ animation: axPulse 3.2s ease-in-out infinite; }}
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}" letter-spacing="0.9">CAUSAL HYPER-FABRIC</text>
      <use href="#axSup" stroke="{t['line_stroke']}" stroke-width="1.8" fill="none"/>
      <use href="#axCau" stroke="{t['line_soft']}" stroke-width="1.4" stroke-dasharray="4 3" fill="none"/>

      <circle r="3.5" fill="{t['accent']}"><animateMotion dur="2.8s" repeatCount="indefinite" begin="-0.7s"><mpath href="#axSup"/></animateMotion></circle>
      <circle r="3" fill="{t['ink']}"><animateMotion dur="3.6s" repeatCount="indefinite" begin="-1.5s"><mpath href="#axCau"/></animateMotion></circle>

      <circle cx="38" cy="66" r="14" fill="{t['bg_card']}" stroke="{t['node_stroke']}" stroke-width="1.4" class="axn"/>
      <text x="38" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="600" fill="{t['ink']}">A1</text>

      <circle cx="108" cy="66" r="16" fill="{t['bg_card']}" stroke="{t['accent']}" stroke-width="1.6"/>
      <text x="108" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{t['ink']}">A2</text>

      <circle cx="178" cy="66" r="14" fill="{t['bg_card']}" stroke="{t['node_stroke']}" stroke-width="1.4" class="axn"/>
      <text x="178" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="600" fill="{t['ink']}">A3</text>

      <circle cx="38" cy="134" r="13" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.3"/>
      <text x="38" y="138" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="600" fill="{t['ink_sub']}">E0</text>

      <circle cx="178" cy="134" r="13" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.3"/>
      <text x="178" y="138" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="600" fill="{t['ink_sub']}">E1</text>

      <line x1="16" y1="176" x2="32" y2="176" stroke="{t['accent']}" stroke-width="1.8"/>
      <text x="38" y="179" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}">supersedes</text>
      <line x1="114" y1="176" x2="130" y2="176" stroke="{t['ink_sub']}" stroke-width="1.4" stroke-dasharray="3 2"/>
      <text x="136" y="179" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}">causes</text>
    """
    return wrap_project_card(
        title="Axiom",
        tag="STORAGE ENGINE",
        desc1="Causal hyper-fabric database built in",
        desc2="Rust with immutable dual-history facts.",
        pills=["Rust", "BTree", "Causal DAG"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        t=t,
        extra_defs=extra_defs,
        extra_css=extra_css,
    )


def build_card_nous(t: dict[str, str]) -> str:
    extra_css = f"""
    @keyframes sweepX {{ 0% {{ transform: translateX(0px); opacity: 0; }} 15% {{ opacity: 0.55; }} 85% {{ opacity: 0.55; }} 100% {{ transform: translateX(194px); opacity: 0; }} }}
    .radar {{ animation: sweepX 3.8s linear infinite; }}
    @keyframes blast1 {{ 0%,100% {{ stroke: {t['blast_a1']}; }} 30% {{ stroke: {t['accent']}; }} }}
    @keyframes blast2 {{ 0%,20%,100% {{ stroke: {t['blast_a2']}; }} 55% {{ stroke: {t['ink']}; }} }}
    @keyframes blast3 {{ 0%,45%,100% {{ stroke: {t['blast_a3']}; }} 80% {{ stroke: {t['accent']}; }} }}
    .b1 {{ animation: blast1 3.2s ease-in-out infinite; }}
    .b2 {{ animation: blast2 3.2s ease-in-out infinite; }}
    .b3 {{ animation: blast3 3.2s ease-in-out infinite; }}
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}" letter-spacing="0.9">AST IMPACT BLAST RADIUS</text>
      <rect x="12" y="34" width="1.5" height="136" fill="{t['accent']}" class="radar"/>

      <path d="M 148 104 L 128 104" stroke="{t['line_stroke']}" stroke-width="1.5" class="b2"/>
      <path d="M 76 104 C 69 104, 69 63, 66 63" stroke="{t['line_soft']}" stroke-width="1.4" fill="none" class="b3"/>
      <path d="M 76 104 C 69 104, 69 143, 66 143" stroke="{t['line_soft']}" stroke-width="1.4" fill="none" class="b3"/>

      <rect x="148" y="88" width="58" height="32" rx="6" fill="{t['bg_card']}" stroke="{t['accent']}" stroke-width="1.4" class="b1"/>
      <text x="177" y="107" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="{t['ink']}">money.ts</text>

      <rect x="76" y="88" width="52" height="32" rx="6" fill="{t['bg_card']}" stroke="{t['node_stroke']}" stroke-width="1.3" class="b2"/>
      <text x="102" y="107" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="500" fill="{t['ink_sub']}">cart.ts</text>

      <rect x="12" y="48" width="54" height="30" rx="6" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.2" class="b3"/>
      <text x="39" y="66" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="500" fill="{t['ink_sub']}">checkout</text>

      <rect x="12" y="128" width="54" height="30" rx="6" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.2" class="b3"/>
      <text x="39" y="146" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="500" fill="{t['ink_sub']}">receipt</text>

      <text x="14" y="182" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}">3 impacted nodes traced</text>
    """
    return wrap_project_card(
        title="Nous",
        tag="CODE INTELLIGENCE",
        desc1="Static AST analysis & dependency graph",
        desc2="platform mapping change blast radius.",
        pills=["Python", "FastAPI", "React 19"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        t=t,
        extra_css=extra_css,
    )


def build_card_myos(t: dict[str, str]) -> str:
    extra_css = """
    @keyframes floatWin { 0%,100% { transform: translateY(0px); } 50% { transform: translateY(-3px); } }
    .fwin { animation: floatWin 4.2s ease-in-out infinite; }
    """
    stage = f"""
      <rect x="12" y="14" width="196" height="148" rx="8" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
      <rect x="12" y="14" width="196" height="18" rx="3" fill="{t['bg_bar']}"/>
      <line x1="12" y1="32" x2="208" y2="32" stroke="{t['border']}" stroke-width="1"/>
      <text x="20" y="26" font-family="{MONO}" font-size="8" font-weight="700" fill="{t['ink']}">ONYX OS</text>
      <text x="200" y="26" text-anchor="end" font-family="{MONO}" font-size="8" fill="{t['ink_mute']}">60 FPS</text>

      <g transform="translate(20, 41)">
        <g class="fwin">
          <rect x="0" y="0" width="108" height="64" rx="6" fill="{t['bg_stage']}" stroke="{t['border_hi']}" stroke-width="1"/>
          <circle cx="10" cy="10" r="2" fill="{t['win_dot']}"/>
          <circle cx="17" cy="10" r="2" fill="{t['win_dot']}"/>
          <circle cx="24" cy="10" r="2" fill="{t['win_dot']}"/>
          <text x="10" y="28" font-family="{MONO}" font-size="8" fill="{t['ink']}">&gt; mount /idb</text>
          <text x="10" y="41" font-family="{MONO}" font-size="8" fill="{t['ink_sub']}">web-audio: ok</text>
          <text x="10" y="54" font-family="{MONO}" font-size="8" fill="{t['accent']}">gpu: active</text>
        </g>
      </g>

      <g transform="translate(120, 78)">
        <rect x="0" y="0" width="80" height="46" rx="6" fill="{t['bg_tile']}" stroke="{t['border']}" stroke-width="1"/>
        <rect x="11" y="20" width="7" height="16" rx="1.5" fill="{t['eq_1']}">
          <animate attributeName="height" values="10;25;10" dur="1.1s" repeatCount="indefinite"/>
          <animate attributeName="y" values="28;13;28" dur="1.1s" repeatCount="indefinite"/>
        </rect>
        <rect x="24" y="14" width="7" height="22" rx="1.5" fill="{t['eq_2']}">
          <animate attributeName="height" values="23;10;23" dur="0.95s" repeatCount="indefinite"/>
          <animate attributeName="y" values="15;28;15" dur="0.95s" repeatCount="indefinite"/>
        </rect>
        <rect x="37" y="10" width="7" height="28" rx="1.5" fill="{t['accent']}">
          <animate attributeName="height" values="14;27;14" dur="1.25s" repeatCount="indefinite"/>
          <animate attributeName="y" values="24;11;24" dur="1.25s" repeatCount="indefinite"/>
        </rect>
        <rect x="50" y="16" width="7" height="20" rx="1.5" fill="{t['eq_4']}">
          <animate attributeName="height" values="21;9;21" dur="1.05s" repeatCount="indefinite"/>
          <animate attributeName="y" values="17;29;17" dur="1.05s" repeatCount="indefinite"/>
        </rect>
        <rect x="63" y="14" width="7" height="22" rx="1.5" fill="{t['eq_5']}">
          <animate attributeName="height" values="12;24;12" dur="1.15s" repeatCount="indefinite"/>
          <animate attributeName="y" values="26;14;26" dur="1.15s" repeatCount="indefinite"/>
        </rect>
      </g>

      <rect x="54" y="138" width="112" height="17" rx="5" fill="{t['bg_stage']}" stroke="{t['border']}" stroke-width="1"/>
      <rect x="66" y="142" width="9" height="9" rx="2" fill="{t['ink']}"/>
      <rect x="83" y="142" width="9" height="9" rx="2" fill="{t['eq_5']}"/>
      <rect x="100" y="142" width="9" height="9" rx="2" fill="{t['accent']}"/>
      <rect x="117" y="142" width="9" height="9" rx="2" fill="{t['eq_2']}"/>
      <rect x="134" y="142" width="9" height="9" rx="2" fill="{t['eq_1']}"/>

      <text x="14" y="182" font-family="{MONO}" font-size="8.5" fill="{t['accent']}">os-onyx.vercel.app</text>
    """
    return wrap_project_card(
        title="MyOs",
        tag="LIVE WEB OS",
        desc1="Hardware-accelerated browser desktop OS",
        desc2="with Web Audio, IndexedDB & windowing.",
        pills=["React 19", "TypeScript", "Motion"],
        cta="LAUNCH LIVE OS ↗",
        stage_svg=stage,
        t=t,
        extra_css=extra_css,
        live=True,
    )


def build_card_algora(t: dict[str, str]) -> str:
    extra_css = """
    @keyframes scanBar { 0% { transform: translateX(0px); } 100% { transform: translateX(154px); } }
    .sbar { animation: scanBar 3.0s steps(8) infinite; }
    """
    bar_specs = [
        (22, t["bar_1"], 42, 84, "2.6s"),
        (44, t["bar_2"], 90, 34, "2.2s"),
        (66, t["bar_3"], 64, 98, "2.9s"),
        (88, t["bar_1"], 30, 74, "2.4s"),
        (110, t["accent"], 84, 48, "2.7s"),
        (132, t["bar_4"], 58, 94, "2.3s"),
        (154, t["bar_5"], 92, 38, "2.8s"),
        (176, t["bar_2"], 40, 80, "2.5s"),
    ]
    bars_svg = []
    for bx, col, h1, h2, dur in bar_specs:
        y1 = 154 - h1
        y2 = 154 - h2
        bars_svg.append(
            f'<rect x="{bx}" y="{y1}" width="14" height="{h1}" rx="2.5" fill="{col}">'
            f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y1};{y2};{y1}" dur="{dur}" repeatCount="indefinite"/>'
            f'</rect>'
        )
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}" letter-spacing="0.9">57 ALGORITHMS · 2D + 3D</text>
      <line x1="14" y1="54" x2="206" y2="54" stroke="{t['grid_line']}" stroke-width="1"/>
      <line x1="14" y1="88" x2="206" y2="88" stroke="{t['grid_line']}" stroke-width="1"/>
      <line x1="14" y1="122" x2="206" y2="122" stroke="{t['grid_line']}" stroke-width="1"/>
      <line x1="14" y1="154" x2="206" y2="154" stroke="{t['axis_line']}" stroke-width="1"/>

      <rect x="20" y="42" width="18" height="112" rx="2.5" fill="{t['ink']}" fill-opacity="{t['scan_op']}" class="sbar"/>
      {"".join(bars_svg)}

      <text x="14" y="182" font-family="{MONO}" font-size="8.5" fill="{t['accent']}">algora-engine.vercel.app</text>
    """
    return wrap_project_card(
        title="Algora",
        tag="LIVE 3D ENGINE",
        desc1="Interactive visualizer for 57 CS algorithms",
        desc2="with 60fps SVG, Three.js & 5-lang sync.",
        pills=["TypeScript", "Three.js", "60fps SVG"],
        cta="LAUNCH VISUALIZER ↗",
        stage_svg=stage,
        t=t,
        extra_css=extra_css,
        live=True,
    )


def build_card_vaultix(t: dict[str, str]) -> str:
    extra_defs = """
    <path id="vIn1" d="M 58 54 C 76 54, 78 96, 86 96"/>
    <path id="vIn2" d="M 58 136 C 76 136, 78 96, 86 96"/>
    <path id="vOut" d="M 134 96 L 158 96"/>
    """
    extra_css = f"""
    @keyframes prismPulse {{ 0%,100% {{ stroke: {t['node_stroke']}; }} 50% {{ stroke: {t['accent']}; }} }}
    .prism {{ animation: prismPulse 2.8s ease-in-out infinite; }}
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}" letter-spacing="0.9">SHA-256 DEDUPLICATION</text>

      <rect x="14" y="38" width="44" height="32" rx="5" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.2"/>
      <text x="36" y="57" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="{t['ink_sub']}">v1.pdf</text>

      <rect x="14" y="120" width="44" height="32" rx="5" fill="{t['bg_card']}" stroke="{t['node_dim']}" stroke-width="1.2"/>
      <text x="36" y="139" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="{t['ink_sub']}">copy</text>

      <use href="#vIn1" stroke="{t['line_soft']}" stroke-width="1.5" fill="none"/>
      <use href="#vIn2" stroke="{t['line_soft']}" stroke-width="1.5" fill="none"/>
      <use href="#vOut" stroke="{t['line_stroke']}" stroke-width="1.8" fill="none"/>

      <circle r="3" fill="{t['ink']}"><animateMotion dur="2.4s" repeatCount="indefinite" begin="-0.6s"><mpath href="#vIn1"/></animateMotion></circle>
      <circle r="3" fill="{t['ink_sub']}"><animateMotion dur="2.4s" repeatCount="indefinite" begin="-1.3s"><mpath href="#vIn2"/></animateMotion></circle>
      <circle r="3.5" fill="{t['accent']}"><animateMotion dur="2.0s" repeatCount="indefinite" begin="-0.4s"><mpath href="#vOut"/></animateMotion></circle>

      <polygon points="108,68 134,96 108,124 82,96" fill="{t['bg_card']}" stroke="{t['node_stroke']}" stroke-width="1.5" class="prism"/>
      <text x="108" y="99" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="700" fill="{t['ink']}">SHA</text>

      <rect x="158" y="72" width="48" height="48" rx="7" fill="{t['bg_card']}" stroke="{t['accent']}" stroke-width="1.4"/>
      <text x="182" y="94" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="700" fill="{t['ink']}">1x</text>
      <text x="182" y="108" text-anchor="middle" font-family="{MONO}" font-size="7.5" fill="{t['ink_sub']}">SHARD</text>

      <text x="14" y="182" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}">0 duplicate bytes stored</text>
    """
    return wrap_project_card(
        title="Vaultix",
        tag="CLOUD STORAGE",
        desc1="Content-addressed cloud storage engine",
        desc2="with SHA-256 dedup & safe rollbacks.",
        pills=["Python", "SHA-256", "APIs"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        t=t,
        extra_defs=extra_defs,
        extra_css=extra_css,
    )


def build_card_mockforge(t: dict[str, str]) -> str:
    extra_css = """
    @keyframes typeW { 0%,100% { width: 22px; } 50% { width: 56px; } }
    @keyframes typeW2 { 0%,100% { width: 48px; } 50% { width: 26px; } }
    @keyframes ping { 0% { r: 3.5; opacity: 0.75; } 100% { r: 14; opacity: 0; } }
    .tw1 { animation: typeW 2.8s ease-in-out infinite; }
    .tw2 { animation: typeW2 2.4s ease-in-out infinite; }
    .mping { animation: ping 2.0s ease-out infinite; }
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}" letter-spacing="0.9">MULTIPLAYER CODE ARENA</text>

      <rect x="14" y="38" width="84" height="114" rx="7" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
      <text x="22" y="53" font-family="{MONO}" font-size="8" font-weight="600" fill="{t['ink']}">P1 · DEV</text>
      <rect x="22" y="64" width="54" height="4.5" rx="1.5" fill="{t['bar_2']}"/>
      <rect x="22" y="76" width="38" height="4.5" rx="1.5" fill="{t['accent']}" class="tw1"/>
      <rect x="22" y="88" width="60" height="4.5" rx="1.5" fill="{t['bar_1']}"/>
      <rect x="22" y="100" width="44" height="4.5" rx="1.5" fill="{t['bar_4']}" class="tw2"/>
      <rect x="22" y="112" width="50" height="4.5" rx="1.5" fill="{t['bar_1']}"/>
      <text x="22" y="140" font-family="{MONO}" font-size="8" fill="{t['ink_sub']}">PASS 12/12</text>

      <rect x="122" y="38" width="84" height="114" rx="7" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
      <text x="130" y="53" font-family="{MONO}" font-size="8" font-weight="600" fill="{t['ink']}">P2 · AI</text>
      <rect x="130" y="64" width="48" height="4.5" rx="1.5" fill="{t['bar_2']}"/>
      <rect x="130" y="76" width="52" height="4.5" rx="1.5" fill="{t['bar_5']}" class="tw2"/>
      <rect x="130" y="88" width="40" height="4.5" rx="1.5" fill="{t['bar_1']}"/>
      <rect x="130" y="100" width="56" height="4.5" rx="1.5" fill="{t['accent']}" class="tw1"/>
      <rect x="130" y="112" width="44" height="4.5" rx="1.5" fill="{t['bar_1']}"/>
      <text x="130" y="140" font-family="{MONO}" font-size="8" fill="{t['ink_sub']}">SYNC 18ms</text>

      <circle cx="110" cy="95" r="3.5" fill="none" stroke="{t['accent']}" stroke-width="1.2" class="mping"/>
      <circle cx="110" cy="95" r="4" fill="{t['accent']}"/>

      <text x="14" y="182" font-family="{MONO}" font-size="8.5" fill="{t['ink_mute']}">WebRTC + Socket.IO Live</text>
    """
    return wrap_project_card(
        title="MockForge",
        tag="AI ARENA · WEBRTC",
        desc1="AI technical interview simulator, code",
        desc2="sandbox & real-time multiplayer arena.",
        pills=["JavaScript", "React", "WebRTC"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        t=t,
        extra_css=extra_css,
    )


# ---------------------------------------------------------------------------
# 4. ENGINEERING PILLARS RIBBON (1120 x 162)
# ---------------------------------------------------------------------------
def build_pillars(t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="162" viewBox="0 0 1120 162" fill="none">
  <title>Engineering Focus Pillars — Dhyanesh S</title>
  <style>
    .num {{ font-family: {MONO}; font-size: 10.5px; font-weight: 600; letter-spacing: 1px; fill: {t['accent']}; }}
    .hdr {{ font-family: {SANS}; font-size: 16.5px; font-weight: 700; fill: {t['ink']}; }}
    .body {{ font-family: {SANS}; font-size: 13px; fill: {t['ink_sub']}; }}
    @keyframes spinSlow {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes pulseOp {{ 0%,100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    .rot {{ transform-box: fill-box; transform-origin: center; animation: spinSlow 18s linear infinite; }}
    .po1 {{ animation: pulseOp 3.2s ease-in-out infinite 0s; }}
    .po2 {{ animation: pulseOp 3.2s ease-in-out infinite -1.1s; }}
    .po3 {{ animation: pulseOp 3.2s ease-in-out infinite -2.2s; }}
  </style>

  <g transform="translate(0, 0)">
    <rect x="1" y="1" width="358" height="160" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
    <g transform="translate(300, 24)">
      <circle cx="18" cy="18" r="15" stroke="{t['border_hi']}" stroke-width="1.2" stroke-dasharray="5 4" class="rot"/>
      <circle cx="18" cy="18" r="4" fill="{t['ink']}" class="po1"/>
    </g>
    <text x="24" y="34" class="num">01 / SYSTEMS</text>
    <text x="24" y="64" class="hdr">Storage &amp; Distributed Backends</text>
    <text x="24" y="92" class="body">Immutable assertions, SHA-256 CAS</text>
    <text x="24" y="112" class="body">deduplication, Redis leases &amp; Postgres locks.</text>
    <text x="24" y="140" font-family="{MONO}" font-size="10.5" fill="{t['ink_mute']}">Axiom · Vaultix · Praxis</text>
  </g>

  <g transform="translate(380, 0)">
    <rect x="1" y="1" width="358" height="160" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
    <g transform="translate(300, 24)">
      <rect x="4" y="4" width="28" height="28" rx="6" stroke="{t['border_hi']}" stroke-width="1.2" class="rot"/>
      <circle cx="18" cy="18" r="4" fill="{t['accent']}" class="po2"/>
    </g>
    <text x="24" y="34" class="num">02 / TOOLING</text>
    <text x="24" y="64" class="hdr">Code Intelligence &amp; Automation</text>
    <text x="24" y="92" class="body">Tree-sitter AST parsing, dependency graphs,</text>
    <text x="24" y="112" class="body">and production data pipelines at MAA.</text>
    <text x="24" y="140" font-family="{MONO}" font-size="10.5" fill="{t['ink_mute']}">Nous · Data Pipelines · AST</text>
  </g>

  <g transform="translate(760, 0)">
    <rect x="1" y="1" width="358" height="160" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
    <g transform="translate(300, 24)">
      <polygon points="18,2 32,10 32,26 18,34 4,26 4,10" stroke="{t['border_hi']}" stroke-width="1.2" class="rot"/>
      <circle cx="18" cy="18" r="4" fill="{t['ink']}" class="po3"/>
    </g>
    <text x="24" y="34" class="num">03 / INTERACTIVE</text>
    <text x="24" y="64" class="hdr">60fps Engines &amp; Web Platforms</text>
    <text x="24" y="92" class="body">Browser OS interfaces, Three.js algorithm</text>
    <text x="24" y="112" class="body">visualizers &amp; real-time WebRTC arenas.</text>
    <text x="24" y="140" font-family="{MONO}" font-size="10.5" fill="{t['ink_mute']}">MyOs · Algora · MockForge</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# 5. UNIFIED MONOCHROME TECH STACK MATRIX (1120 x 292)
# ---------------------------------------------------------------------------
def build_stack(icons: dict[str, dict[str, str]], t: dict[str, str]) -> str:
    groups = [
        ("LANGUAGES", ["Rust", "Python", "TypeScript", "JavaScript", "SQL"]),
        ("BACKEND & DATA", ["FastAPI", "Node.js", "PostgreSQL", "Redis", "SQLite"]),
        ("FRONTEND & UI", ["React", "Next.js", "Tailwind CSS", "Flutter", "HTML5"]),
        ("INFRA & DEVOPS", ["Docker", "Linux", "Git", "GitHub", "Vercel"]),
    ]

    tiles = []
    quad_coords = [(18, 18), (570, 18), (18, 154), (570, 154)]
    for (qx, qy), (gtitle, items) in zip(quad_coords, groups):
        tiles.append(
            f'<rect x="{qx}" y="{qy}" width="532" height="120" rx="9" fill="{t["bg_stage"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<text x="{qx+16}" y="{qy+23}" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.1" fill="{t["ink_mute"]}">{escape(gtitle)}</text>'
        )
        for i, name in enumerate(items):
            tx = qx + 14 + i * 101.5
            ty = qy + 38
            icon = icons.get(name, {"path": "M12 2L2 22h20L12 2z"})
            short = "Tailwind" if name == "Tailwind CSS" else name
            tiles.append(
                f'<rect x="{tx:.1f}" y="{ty}" width="93" height="68" rx="7" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<g transform="translate({tx+34.5:.1f}, {ty+12}) scale(1.0)" fill="{t["icon_fill"]}"><path d="{icon["path"]}"/></g>'
                f'<text x="{tx+46.5:.1f}" y="{ty+55}" text-anchor="middle" font-family="{SANS}" font-size="11" font-weight="500" fill="{t["ink_sub"]}">{escape(short)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="292" viewBox="0 0 1120 292" fill="none">
  <title>Tech Stack Matrix — Dhyanesh S</title>
  <rect x="1" y="1" width="1118" height="290" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
  {"".join(tiles)}
</svg>"""


# ---------------------------------------------------------------------------
# 6. MONOCHROME TELEMETRY DASHBOARD (1120 x 350)
# ---------------------------------------------------------------------------
def build_telemetry(stats: dict, t: dict[str, str]) -> str:
    weekly = stats["weekly_26"]
    max_w = max(weekly) if max(weekly) > 0 else 1
    langs = stats["langs"]
    total_bytes = sum(v for _, v, _ in langs) or 1

    bars = []
    pts = []
    bar_base_y = 300
    chart_h = 110
    for i, val in enumerate(weekly):
        bx = 34 + i * 24
        bh = max(3.5, chart_h * val / max_w)
        by = bar_base_y - bh
        is_peak = val == max_w
        fill = t["accent"] if is_peak else (t["vel_hi"] if val > max_w * 0.45 else (t["vel_mid"] if val > 0 else t["bar_zero"]))
        delay = i * 0.05
        bars.append(
            f'<rect x="{bx}" y="{by:.1f}" width="15" height="{bh:.1f}" rx="2.5" fill="{fill}">'
            f'<animate attributeName="opacity" values="0.8;1;0.8" dur="{3.2 + (i%4)*0.4:.1f}s" begin="-{delay:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
        pts.append(f"{bx + 7.5:.1f},{by:.1f}")

    polyline = " ".join(pts)
    date_labels = stats["week_labels"]

    lang_palette = [t["accent"], t["lang_1"], t["lang_2"], t["lang_3"], t["lang_4"], t["lang_5"]]
    seg_x = 696.0
    bar_w = 388.0
    lang_segs = []
    lang_legend = []
    for idx, (lname, lbytes, _lcol) in enumerate(langs[:6]):
        frac = lbytes / total_bytes
        sw = max(4.0, bar_w * frac)
        col = lang_palette[idx % len(lang_palette)]
        lang_segs.append(
            f'<rect x="{seg_x:.1f}" y="196" width="{max(sw - 2.5, 2):.1f}" height="12" rx="3" fill="{col}"/>'
        )
        seg_x += sw
        col_i = idx % 2
        row_i = idx // 2
        lx = 696 + col_i * 198
        ly = 238 + row_i * 29
        lang_legend.append(
            f'<rect x="{lx}" y="{ly-9}" width="9" height="9" rx="2" fill="{col}"/>'
            f'<text x="{lx+17}" y="{ly}" font-family="{SANS}" font-size="12.5" font-weight="500" fill="{t["ink"]}">{escape(lname)}</text>'
            f'<text x="{lx+174}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{t["ink_mute"]}">{frac*100:.1f}%</text>'
        )

    kpis = [
        (str(stats["total_contribs"]), "YEARLY CONTRIBUTIONS", True),
        (str(stats["total_commits"]), "COMMITS SHIPPED", False),
        (f'{stats["longest_streak"]}d', "LONGEST STREAK (26W)", False),
        (str(max_w), "PEAK WEEK OUTPUT", False),
    ]
    kpi_svg = []
    for i, (val, lbl, hi) in enumerate(kpis):
        kx = 24 + i * 272
        val_col = t["accent"] if hi else t["ink"]
        kpi_svg.append(
            f'<rect x="{kx}" y="58" width="256" height="76" rx="9" fill="{t["bg_tile"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{kx+18}" y="99" font-family="{SANS}" font-size="31" font-weight="700" fill="{val_col}">{escape(val)}</text>'
            f'<text x="{kx+18}" y="120" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="0.8" fill="{t["ink_mute"]}">{escape(lbl)}</text>'
        )

    updated = datetime.now(timezone.utc).strftime("%d %b %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="350" viewBox="0 0 1120 350" fill="none">
  <title>Live GitHub Telemetry &amp; Code DNA — Dhyanesh2603</title>
  <style>
    @keyframes dotPulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .live {{ animation: dotPulse 2.2s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="1118" height="348" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>

  <circle cx="32" cy="30" r="3.5" fill="{t['accent']}" class="live"/>
  <text x="45" y="34" font-family="{MONO}" font-size="11.5" font-weight="600" letter-spacing="1.1" fill="{t['ink']}">GITHUB TELEMETRY · 26-WEEK PULSE</text>
  <text x="1088" y="34" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t['ink_mute']}">SYNCED · {updated}</text>

  {"".join(kpi_svg)}

  <rect x="24" y="152" width="644" height="174" rx="9" fill="{t['bg_stage']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="38" y="176" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="0.9" fill="{t['ink_mute']}">WEEKLY VELOCITY (LAST 26 WEEKS)</text>
  <line x1="34" y1="222" x2="652" y2="222" stroke="{t['grid_line']}" stroke-width="1" stroke-dasharray="2 4"/>
  <line x1="34" y1="261" x2="652" y2="261" stroke="{t['grid_line']}" stroke-width="1" stroke-dasharray="2 4"/>
  <line x1="34" y1="300" x2="652" y2="300" stroke="{t['axis_line']}" stroke-width="1"/>
  {"".join(bars)}
  <polyline points="{polyline}" fill="none" stroke="{t['ink']}" stroke-width="1.2" stroke-opacity="0.32"/>
  <text x="34" y="317" font-family="{MONO}" font-size="9.5" fill="{t['ink_mute']}">{escape(date_labels[0])}</text>
  <text x="235" y="317" font-family="{MONO}" font-size="9.5" fill="{t['ink_mute']}">{escape(date_labels[1])}</text>
  <text x="440" y="317" font-family="{MONO}" font-size="9.5" fill="{t['ink_mute']}">{escape(date_labels[2])}</text>
  <text x="652" y="317" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t['ink_sub']}">{escape(date_labels[3])}</text>

  <rect x="682" y="152" width="414" height="174" rx="9" fill="{t['bg_stage']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="696" y="176" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="0.9" fill="{t['ink_mute']}">LANGUAGE SHARE (PUBLIC REPOS)</text>
  {"".join(lang_segs)}
  {"".join(lang_legend)}
</svg>"""


# ---------------------------------------------------------------------------
# 7. MONOCHROME ANIMATED CONTRIBUTION MATRIX (1120 x 198)
# ---------------------------------------------------------------------------
def build_contrib_snake(stats: dict, t: dict[str, str]) -> str:
    weeks = stats["weeks_52"]
    cell = 15
    gap = 4.6
    step = cell + gap
    start_x = 48.0
    start_y = 40.0

    def cell_fill(c: int) -> str:
        if c == 0:
            return t["mat_0"]
        if c <= 2:
            return t["mat_1"]
        if c <= 6:
            return t["mat_2"]
        if c <= 14:
            return t["mat_3"]
        return t["accent"]

    rects = []
    path_coords: list[tuple[float, float]] = []
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        for d in days:
            di = d["weekday"]
            cx = start_x + wi * step
            cy = start_y + di * step
            c = d["contributionCount"]
            rects.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{cell_fill(c)}"/>'
            )
        if wi % 2 == 0:
            path_coords.append((start_x + wi * step + cell / 2, start_y + cell / 2))
            path_coords.append((start_x + wi * step + cell / 2, start_y + 6 * step + cell / 2))
        else:
            path_coords.append((start_x + wi * step + cell / 2, start_y + 6 * step + cell / 2))
            path_coords.append((start_x + wi * step + cell / 2, start_y + cell / 2))

    snake_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in path_coords)

    segments = []
    seg_styles = [
        (6.2, t["ink"], "-15.00s"),
        (5.6, t["accent"], "-14.84s"),
        (5.0, t["snake_2"], "-14.68s"),
        (4.4, t["snake_3"], "-14.52s"),
        (3.8, t["snake_4"], "-14.36s"),
        (3.0, t["snake_5"], "-14.20s"),
    ]
    for radius, col, beg in seg_styles:
        segments.append(
            f'<circle r="{radius}" fill="{col}">'
            f'<animateMotion dur="30s" repeatCount="indefinite" begin="{beg}"><mpath href="#snakeTrack"/></animateMotion>'
            f'</circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="198" viewBox="0 0 1120 198" fill="none">
  <title>Animated 52-Week Contribution Matrix — Dhyanesh2603</title>
  <defs>
    <path id="snakeTrack" d="{snake_d}"/>
  </defs>
  <rect x="1" y="1" width="1118" height="196" rx="12" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1.1"/>
  <text x="48" y="25" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1" fill="{t['ink_mute']}">CONTRIBUTION MATRIX · 52 WEEKS</text>

  <g transform="translate(918, 14)">
    <text x="0" y="10" font-family="{MONO}" font-size="9" fill="{t['ink_mute']}">LESS</text>
    <rect x="34" y="1" width="11" height="11" rx="2.5" fill="{t['mat_0']}"/>
    <rect x="49" y="1" width="11" height="11" rx="2.5" fill="{t['mat_1']}"/>
    <rect x="64" y="1" width="11" height="11" rx="2.5" fill="{t['mat_2']}"/>
    <rect x="79" y="1" width="11" height="11" rx="2.5" fill="{t['mat_3']}"/>
    <rect x="94" y="1" width="11" height="11" rx="2.5" fill="{t['accent']}"/>
    <text x="114" y="10" font-family="{MONO}" font-size="9" fill="{t['ink_mute']}">MORE</text>
  </g>

  {"".join(rects)}
  <g>{"".join(reversed(segments))}</g>
</svg>"""


# ---------------------------------------------------------------------------
# 8. SECTION HEADERS (1120 x 34) & MINIMAL WAVE FOOTER (1120 x 98)
# ---------------------------------------------------------------------------
def build_section_header(num: str, title: str, right_meta: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="34" viewBox="0 0 1120 34" fill="none">
  <title>{escape(title)}</title>
  <text x="0" y="21" font-family="{MONO}" font-size="11" font-weight="700" fill="{t['accent']}">{escape(num)}</text>
  <text x="28" y="21" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.6" fill="{t['ink']}">{escape(title)}</text>
  <line x1="{44 + len(title)*9.2:.0f}" y1="17" x2="{1108 - len(right_meta)*7.0:.0f}" y2="17" stroke="{t['border']}" stroke-width="1"/>
  <text x="1120" y="20.5" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="0.6" fill="{t['ink_mute']}">{escape(right_meta)}</text>
</svg>"""


def build_footer(t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="98" viewBox="0 0 1120 98" fill="none">
  <title>Dhyanesh S — Open to Engineering Roles &amp; Collaboration</title>
  <defs>
    <clipPath id="fclip"><rect x="1" y="1" width="1118" height="96" rx="12"/></clipPath>
  </defs>
  <style>
    @keyframes waveSlide {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-280px); }}
    }}
    .w1 {{ animation: waveSlide 12s linear infinite; }}
    .w2 {{ animation: waveSlide 16s linear infinite reverse; }}
  </style>
  <g clip-path="url(#fclip)">
    <rect x="0" y="0" width="1120" height="98" fill="{t['bg_card']}"/>
    <path class="w1" d="M 0 70 Q 70 54, 140 70 T 280 70 T 420 70 T 560 70 T 700 70 T 840 70 T 980 70 T 1120 70 T 1260 70 T 1400 70" stroke="{t['wave_1']}" stroke-width="1.3" fill="none"/>
    <path class="w2" d="M 0 76 Q 70 88, 140 76 T 280 76 T 420 76 T 560 76 T 700 76 T 840 76 T 980 76 T 1120 76 T 1260 76 T 1400 76" stroke="{t['accent']}" stroke-opacity="0.35" stroke-width="1.1" fill="none"/>
    <text x="560" y="40" text-anchor="middle" font-family="{SANS}" font-size="15.5" font-weight="600" fill="{t['ink']}">Open to engineering internships, ambitious systems, and open-source collaboration.</text>
    <text x="560" y="61" text-anchor="middle" font-family="{MONO}" font-size="10.5" letter-spacing="1.1" fill="{t['ink_mute']}">DHYANESH S · DHYANESH263@GMAIL.COM</text>
  </g>
  <rect x="1" y="1" width="1118" height="96" rx="12" stroke="{t['border']}" stroke-width="1.1" fill="none"/>
</svg>"""


def compute_stats(user_data: dict) -> dict:
    cal = user_data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    weeks_52 = weeks[-52:] if len(weeks) >= 52 else weeks
    all_days = [d for w in weeks for d in w["contributionDays"]]
    last_182 = all_days[-182:]
    counts = [d["contributionCount"] for d in last_182]

    run = best = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        best = max(best, run)

    weekly_26 = [sum(counts[i : i + 7]) for i in range(0, len(counts), 7)][:26]

    def fmt_date(iso: str) -> str:
        return datetime.fromisoformat(iso).strftime("%d %b")

    week_labels = [
        fmt_date(last_182[0]["date"]),
        fmt_date(last_182[min(60, len(last_182) - 1)]["date"]),
        fmt_date(last_182[min(120, len(last_182) - 1)]["date"]),
        fmt_date(last_182[-1]["date"]),
    ]

    lang_bytes: Counter[str] = Counter()
    repos = user_data["repositories"]["nodes"]
    for repo in repos:
        if repo["name"].lower() == OWNER.lower():
            continue
        for edge in repo["languages"]["edges"]:
            lname = edge["node"]["name"]
            lang_bytes[lname] += edge["size"]

    top5 = lang_bytes.most_common(5)
    other = sum(v for _, v in lang_bytes.most_common()[5:])
    langs = [(k, v, "") for k, v in top5]
    if other > 0:
        langs.append(("Other", other, ""))

    return {
        "total_contribs": cal["totalContributions"],
        "total_commits": user_data["contributionsCollection"]["totalCommitContributions"],
        "public_repos": len(repos),
        "longest_streak": best,
        "weekly_26": weekly_26,
        "week_labels": week_labels,
        "weeks_52": weeks_52,
        "langs": langs,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build dual-theme (light + dark) animated GitHub profile SVGs.")
    parser.add_argument("--cache", type=Path, default=None, help="Optional cached GraphQL JSON file.")
    parser.add_argument("--telemetry-only", action="store_true", help="Only regenerate live telemetry & matrix SVGs.")
    args = parser.parse_args()

    user_data = fetch_telemetry(args.cache)
    stats = compute_stats(user_data)
    icons = {} if args.telemetry_only else load_brand_icons()

    for theme_name, t in THEMES.items():
        save_svg(theme_name, "hero.svg", build_hero(stats, t))
        save_svg(theme_name, "telemetry.svg", build_telemetry(stats, t))
        save_svg(theme_name, "contrib-snake.svg", build_contrib_snake(stats, t))

        if not args.telemetry_only:
            save_svg(theme_name, "card-axiom.svg", build_card_axiom(t))
            save_svg(theme_name, "card-nous.svg", build_card_nous(t))
            save_svg(theme_name, "card-myos.svg", build_card_myos(t))
            save_svg(theme_name, "card-algora.svg", build_card_algora(t))
            save_svg(theme_name, "card-vaultix.svg", build_card_vaultix(t))
            save_svg(theme_name, "card-mockforge.svg", build_card_mockforge(t))
            save_svg(theme_name, "pillars.svg", build_pillars(t))
            save_svg(theme_name, "stack.svg", build_stack(icons, t))
            save_svg(theme_name, "footer.svg", build_footer(t))

            save_svg(theme_name, "sec-work.svg", build_section_header("01", "SELECTED SYSTEMS & BUILDS", "CLICK ANY CARD", t))
            save_svg(theme_name, "sec-focus.svg", build_section_header("02", "ENGINEERING FOCUS", "SYSTEMS · TOOLING · INTERACTIVE", t))
            save_svg(theme_name, "sec-stack.svg", build_section_header("03", "TECH STACK", "CORE LANGUAGES & INFRA", t))
            save_svg(theme_name, "sec-telemetry.svg", build_section_header("04", "ACTIVITY & TELEMETRY", "AUTO-SYNCED DAILY", t))

            save_svg(
                theme_name,
                "btn-myos.svg",
                build_action_button(
                    "Launch MyOs",
                    "os-onyx.vercel.app",
                    f'<rect x="2" y="3" width="20" height="14" rx="2.5" stroke="{t["accent"]}" stroke-width="1.6"/><line x1="8" y1="21" x2="16" y2="21" stroke="{t["accent"]}" stroke-width="1.6" stroke-linecap="round"/><line x1="12" y1="17" x2="12" y2="21" stroke="{t["accent"]}" stroke-width="1.6"/>',
                    t,
                    primary=True,
                ),
            )
            save_svg(
                theme_name,
                "btn-algora.svg",
                build_action_button(
                    "Try Algora 3D",
                    "algora-engine.vercel",
                    f'<rect x="3" y="13" width="4" height="8" rx="1" fill="{t["accent"]}"/><rect x="10" y="7" width="4" height="14" rx="1" fill="{t["ink"]}"/><rect x="17" y="3" width="4" height="18" rx="1" fill="{t["ink_sub"]}"/>',
                    t,
                    primary=True,
                ),
            )
            save_svg(
                theme_name,
                "btn-source.svg",
                build_action_button(
                    "Source Guide",
                    "5 code deep-dives",
                    f'<path d="M8 7L3 12l5 5M16 7l5 5-5 5M14 4l-4 16" stroke="{t["ink_sub"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
                    t,
                ),
            )
            save_svg(
                theme_name,
                "btn-linkedin.svg",
                build_action_button(
                    "LinkedIn",
                    "Connect with me",
                    f'<rect x="3" y="3" width="18" height="18" rx="3" stroke="{t["ink_sub"]}" stroke-width="1.6"/><circle cx="8" cy="8.5" r="1.2" fill="{t["ink_sub"]}"/><line x1="8" y1="11.5" x2="8" y2="16.5" stroke="{t["ink_sub"]}" stroke-width="1.6" stroke-linecap="round"/><path d="M12 16.5v-5m0 1.5c0-1.4 1.1-2 2.2-2s2.3.7 2.3 2.3v3.2" stroke="{t["ink_sub"]}" stroke-width="1.6" stroke-linecap="round"/>',
                    t,
                ),
            )
            save_svg(
                theme_name,
                "btn-email.svg",
                build_action_button(
                    "Email Me",
                    "dhyanesh263@gmail",
                    f'<rect x="2.5" y="4.5" width="19" height="15" rx="2.5" stroke="{t["ink_sub"]}" stroke-width="1.6"/><path d="M4 6.5l8 6.5 8-6.5" stroke="{t["ink_sub"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
                    t,
                ),
            )

    print(f"Generated dual-theme (light + dark) assets in {OUT_ROOT}")


if __name__ == "__main__":
    main()
