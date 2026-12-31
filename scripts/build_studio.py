"""Build all animated visual SVGs for the Dhyanesh2603 GitHub Profile Studio.

Generates cohesive, self-contained, animated SVGs (CSS @keyframes + SMIL)
with zero external runtime dependencies. Can run locally (using `gh` CLI or
cached telemetry JSON) and inside GitHub Actions (using `GITHUB_TOKEN`).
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
OUT_DIR = ROOT / "assets" / "studio"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'SF Pro Display', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SF Mono', ui-monospace, Consolas, monospace"

# Palette — Obsidian Telemetry Studio
BG_DEEP = "#090C10"
BG_CARD = "#0D1117"
BG_TILE = "#131922"
BORDER = "#21262D"
BORDER_HI = "#30363D"
TEXT_MAIN = "#F0F6FC"
TEXT_SUB = "#9BA6B4"
TEXT_MUTE = "#6E7681"
CYAN = "#38BDF8"
AMBER = "#F59E0B"
EMERALD = "#34D399"
VIOLET = "#A78BFA"
ROSE = "#FB7185"
BLUE = "#60A5FA"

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


def save_svg(filename: str, svg: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Strict XML well-formedness check before writing
    fromstring(svg)
    dest = OUT_DIR / filename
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

    # Fallback to `gh` CLI
    raw = subprocess.check_output(
        ["gh", "api", "graphql", "-F", f"login={OWNER}", "-f", f"query={GRAPHQL_QUERY}"],
        text=True,
    )
    return json.loads(raw)["data"]["user"]


def load_brand_icons() -> dict[str, dict[str, str]]:
    """Load official Simple-Icons SVG paths from assets/stack/*.svg."""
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
# 1. ANIMATED HERO BANNER (1120 x 360)
# ---------------------------------------------------------------------------
def build_hero(stats: dict) -> str:
    total_contribs = stats["total_contribs"]
    public_repos = stats["public_repos"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="360" viewBox="0 0 1120 360" fill="none">
  <title>Dhyanesh S — Systems, Tooling &amp; Interactive Web Studio</title>
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1120" y2="360" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#080B10"/>
      <stop offset="55%" stop-color="#0D121A"/>
      <stop offset="100%" stop-color="#0A0E16"/>
    </linearGradient>
    <radialGradient id="glowCyan" cx="0.16" cy="0.18" r="0.52">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="0.82" cy="0.24" r="0.45">
      <stop offset="0%" stop-color="#A78BFA" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#A78BFA" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowAmber" cx="0.72" cy="0.92" r="0.38">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="45%" stop-color="#E0F2FE"/>
      <stop offset="75%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
      <animate attributeName="x1" values="-40%;100%;-40%" dur="8s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="60%;200%;60%" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="scanLine" x1="0" y1="0" x2="1120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#A78BFA" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dotGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#30363D" fill-opacity="0.55"/>
    </pattern>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="1118" height="358" rx="18"/>
    </clipPath>
    <path id="edge1" d="M 98 94 C 138 94, 140 48, 174 48"/>
    <path id="edge2" d="M 98 94 C 138 94, 140 132, 174 132"/>
    <path id="edge3" d="M 250 48 C 288 48, 290 92, 326 92"/>
    <path id="edge4" d="M 258 132 C 292 132, 294 92, 326 92"/>
  </defs>
  <style>
    .title {{ font-family: {SANS}; font-size: 52px; font-weight: 800; letter-spacing: -1.4px; fill: url(#nameGrad); }}
    .sub {{ font-family: {SANS}; font-size: 16.5px; font-weight: 400; fill: #9BA6B4; }}
    .pill-txt {{ font-family: {MONO}; font-size: 11px; font-weight: 600; letter-spacing: 0.9px; fill: #34D399; }}
    .chip-txt {{ font-family: {MONO}; font-size: 12px; font-weight: 500; fill: #C9D1D9; }}
    .role {{ font-family: {MONO}; font-size: 14.5px; font-weight: 600; letter-spacing: 0.5px; fill: #38BDF8; opacity: 0; }}
    .term-head {{ font-family: {MONO}; font-size: 11px; fill: #7D8590; }}
    .term-line {{ font-family: {MONO}; font-size: 12px; fill: #C9D1D9; }}
    .term-key {{ fill: #38BDF8; font-weight: 600; }}
    .term-dim {{ fill: #7D8590; }}
    .term-ok {{ fill: #34D399; font-weight: 600; }}
    .node-lbl {{ font-family: {MONO}; font-size: 9.5px; font-weight: 700; letter-spacing: 0.6px; fill: #E6EDF3; }}

    @keyframes pulseRing {{
      0% {{ r: 4; opacity: 0.9; }}
      100% {{ r: 11; opacity: 0; }}
    }}
    .sonar {{ animation: pulseRing 2.2s cubic-bezier(0.2, 0.7, 0.2, 1) infinite; }}

    @keyframes roleCycle {{
      0%, 21% {{ opacity: 1; transform: translateY(0px); }}
      24%, 96% {{ opacity: 0; transform: translateY(-6px); }}
      98% {{ opacity: 0; transform: translateY(6px); }}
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
    .cursor {{ animation: blink 1.05s steps(1) infinite; }}

    @keyframes scanMove {{
      0% {{ transform: translateY(0px); opacity: 0; }}
      15% {{ opacity: 0.7; }}
      85% {{ opacity: 0.7; }}
      100% {{ transform: translateY(356px); opacity: 0; }}
    }}
    .scan {{ animation: scanMove 9s linear infinite; }}

    @keyframes nodeBeat {{
      0%, 100% {{ stroke-opacity: 0.45; }}
      50% {{ stroke-opacity: 1; }}
    }}
    .nbeat1 {{ animation: nodeBeat 3.2s ease-in-out infinite 0s; }}
    .nbeat2 {{ animation: nodeBeat 3.2s ease-in-out infinite -0.8s; }}
    .nbeat3 {{ animation: nodeBeat 3.2s ease-in-out infinite -1.6s; }}
    .nbeat4 {{ animation: nodeBeat 3.2s ease-in-out infinite -2.4s; }}

    @keyframes termPulse {{
      0%, 100% {{ opacity: 0.92; }}
      50% {{ opacity: 1; }}
    }}
    .tl1 {{ animation: termPulse 4s ease-in-out infinite 0s; }}
    .tl2 {{ animation: termPulse 4s ease-in-out infinite -1s; }}
    .tl3 {{ animation: termPulse 4s ease-in-out infinite -2s; }}
    .tl4 {{ animation: termPulse 4s ease-in-out infinite -3s; }}
  </style>

  <g clip-path="url(#heroClip)">
    <!-- Base canvas & atmospheric lighting -->
    <rect x="0" y="0" width="1120" height="360" fill="url(#bgGrad)"/>
    <rect x="0" y="0" width="1120" height="360" fill="url(#dotGrid)"/>
    <rect x="0" y="0" width="1120" height="360" fill="url(#glowCyan)"/>
    <rect x="0" y="0" width="1120" height="360" fill="url(#glowViolet)"/>
    <rect x="0" y="0" width="1120" height="360" fill="url(#glowAmber)"/>

    <!-- Subtle top highlight & animated scan beam -->
    <rect x="0" y="0" width="1120" height="2" fill="url(#scanLine)"/>
    <rect x="0" y="0" width="1120" height="1.5" fill="url(#scanLine)" class="scan"/>

    <!-- Decorative faint orbital arcs -->
    <path d="M -40 310 Q 260 225, 580 325 T 1160 275" stroke="#38BDF8" stroke-opacity="0.11" stroke-width="1.2" fill="none"/>
    <path d="M -40 332 Q 300 265, 620 342 T 1160 302" stroke="#A78BFA" stroke-opacity="0.09" stroke-width="1.2" fill="none"/>

    <!-- LEFT COLUMN: Identity & Visual Signals -->
    <!-- Status beacon pill -->
    <g transform="translate(48, 38)">
      <rect x="0" y="0" width="336" height="28" rx="14" fill="#0B1E19" stroke="#1E4D3E" stroke-width="1"/>
      <circle cx="17" cy="14" r="4" fill="#34D399" class="sonar"/>
      <circle cx="17" cy="14" r="4" fill="#34D399"/>
      <text x="31" y="18" class="pill-txt">OPEN TO INTERNSHIPS &amp; OSS COLLAB</text>
    </g>

    <!-- Main Name -->
    <text x="48" y="132" class="title">DHYANESH S</text>

    <!-- Animated Cycling Role Bar -->
    <g transform="translate(48, 152)">
      <rect x="0" y="0" width="444" height="34" rx="8" fill="#101722" stroke="#223044" stroke-width="1"/>
      <text x="14" y="21.5" font-family="{MONO}" font-size="13" font-weight="700" fill="#F59E0B">❯</text>
      <text x="32" y="21.5" class="role r1">SYSTEMS &amp; CAUSAL STORAGE ARCHITECT</text>
      <text x="32" y="21.5" class="role r2">CODE INTELLIGENCE &amp; AST TOOLING</text>
      <text x="32" y="21.5" class="role r3">FULL-STACK &amp; HARDWARE-ACCEL WEB OS</text>
      <text x="32" y="21.5" class="role r4">DATA PIPELINES &amp; WORKFLOW AUTOMATION</text>
      <rect x="424" y="9" width="7" height="16" rx="1.5" fill="#38BDF8" class="cursor"/>
    </g>

    <!-- Concise 2-line punchy positioning -->
    <text x="48" y="220" class="sub">Engineering storage engines, static code-intelligence graphs,</text>
    <text x="48" y="244" class="sub">and 60fps interactive developer platforms from first principles.</text>

    <!-- Bottom Metadata Chips -->
    <g transform="translate(48, 274)">
      <!-- Chip 1: VIT -->
      <rect x="0" y="0" width="176" height="32" rx="8" fill="#131922" stroke="#242C37" stroke-width="1"/>
      <circle cx="16" cy="16" r="4" fill="#38BDF8"/>
      <text x="29" y="20" class="chip-txt">CS · VIT Vellore</text>

      <!-- Chip 2: MAA -->
      <rect x="188" y="0" width="234" height="32" rx="8" fill="#131922" stroke="#242C37" stroke-width="1"/>
      <circle cx="204" cy="16" r="4" fill="#F59E0B"/>
      <text x="217" y="20" class="chip-txt">MAA Business Solutions</text>

      <!-- Chip 3: Live count -->
      <rect x="434" y="0" width="144" height="32" rx="8" fill="#131922" stroke="#242C37" stroke-width="1"/>
      <circle cx="450" cy="16" r="4" fill="#A78BFA"/>
      <text x="463" y="20" class="chip-txt">{public_repos} Public Repos</text>
    </g>

    <!-- RIGHT COLUMN: Animated Live Kernel / System Topology Panel -->
    <g transform="translate(632, 30)">
      <rect x="0" y="0" width="444" height="300" rx="14" fill="#0B0F15" stroke="#26303F" stroke-width="1.2"/>
      <!-- Window chrome -->
      <path d="M 0 14 Q 0 0 14 0 L 430 0 Q 444 0 444 14 L 444 34 L 0 34 Z" fill="#121821"/>
      <line x1="0" y1="34" x2="444" y2="34" stroke="#212834" stroke-width="1"/>
      <circle cx="18" cy="17" r="4.5" fill="#FF5F56"/>
      <circle cx="34" cy="17" r="4.5" fill="#FFBD2E"/>
      <circle cx="50" cy="17" r="4.5" fill="#27C93F"/>
      <text x="222" y="21" text-anchor="middle" class="term-head">dhyanesh@studio — live topology</text>
      <circle cx="424" cy="17" r="3.5" fill="#34D399"/>

      <!-- Upper Pane: Animated System Fabric Graph -->
      <g transform="translate(8, 36)">
        <rect x="6" y="6" width="416" height="148" rx="10" fill="#090D12" stroke="#1B222D" stroke-width="1"/>
        <!-- Grid lines inside graph -->
        <line x1="6" y1="55" x2="422" y2="55" stroke="#18202B" stroke-width="1" stroke-dasharray="3 4"/>
        <line x1="6" y1="105" x2="422" y2="105" stroke="#18202B" stroke-width="1" stroke-dasharray="3 4"/>

        <!-- Connecting Bezier Pipes -->
        <use href="#edge1" stroke="#38BDF8" stroke-opacity="0.32" stroke-width="1.8" fill="none"/>
        <use href="#edge2" stroke="#A78BFA" stroke-opacity="0.32" stroke-width="1.8" fill="none"/>
        <use href="#edge3" stroke="#F59E0B" stroke-opacity="0.32" stroke-width="1.8" fill="none"/>
        <use href="#edge4" stroke="#34D399" stroke-opacity="0.32" stroke-width="1.8" fill="none"/>

        <!-- Animated Data Packets flying along edges -->
        <circle r="3.5" fill="#38BDF8">
          <animateMotion dur="2.4s" repeatCount="indefinite" begin="-0.4s"><mpath href="#edge1"/></animateMotion>
        </circle>
        <circle r="3.5" fill="#A78BFA">
          <animateMotion dur="2.8s" repeatCount="indefinite" begin="-1.2s"><mpath href="#edge2"/></animateMotion>
        </circle>
        <circle r="3.5" fill="#F59E0B">
          <animateMotion dur="2.2s" repeatCount="indefinite" begin="-0.9s"><mpath href="#edge3"/></animateMotion>
        </circle>
        <circle r="3.5" fill="#34D399">
          <animateMotion dur="2.6s" repeatCount="indefinite" begin="-1.7s"><mpath href="#edge4"/></animateMotion>
        </circle>

        <!-- Node 1: AXIOM (Rust) -->
        <g transform="translate(26, 76)">
          <rect x="0" y="0" width="72" height="36" rx="8" fill="#171412" stroke="#F59E0B" stroke-width="1.2" class="nbeat1"/>
          <circle cx="13" cy="18" r="3.5" fill="#F59E0B"/>
          <text x="23" y="21.5" class="node-lbl">AXIOM</text>
        </g>

        <!-- Node 2: NOUS (AST) -->
        <g transform="translate(174, 30)">
          <rect x="0" y="0" width="76" height="36" rx="8" fill="#141320" stroke="#A78BFA" stroke-width="1.2" class="nbeat2"/>
          <circle cx="13" cy="18" r="3.5" fill="#A78BFA"/>
          <text x="23" y="21.5" class="node-lbl">NOUS</text>
        </g>

        <!-- Node 3: VAULTIX (CAS) -->
        <g transform="translate(174, 114)">
          <rect x="0" y="0" width="84" height="36" rx="8" fill="#101824" stroke="#60A5FA" stroke-width="1.2" class="nbeat3"/>
          <circle cx="13" cy="18" r="3.5" fill="#60A5FA"/>
          <text x="23" y="21.5" class="node-lbl">VAULTIX</text>
        </g>

        <!-- Node 4: MYOS / ALGORA (UI Engine) -->
        <g transform="translate(326, 74)">
          <rect x="0" y="0" width="84" height="36" rx="8" fill="#0E1D23" stroke="#34D399" stroke-width="1.2" class="nbeat4"/>
          <circle cx="13" cy="18" r="3.5" fill="#34D399"/>
          <text x="23" y="21.5" class="node-lbl">WEB OS</text>
        </g>

        <text x="18" y="24" font-family="{MONO}" font-size="9.5" fill="#6E7681" letter-spacing="0.8">SYSTEMS FABRIC · LIVE SIGNAL FLOW</text>
      </g>

      <!-- Lower Pane: Terminal Telemetry Lines -->
      <g transform="translate(20, 212)">
        <text x="0" y="0" class="term-line tl1"><tspan class="term-ok">$</tspan> <tspan class="term-key">whoami</tspan> <tspan class="term-dim">--craft</tspan></text>
        <text x="0" y="22" class="term-line tl2"><tspan class="term-dim">▸ core   </tspan>Rust · Python · TypeScript · React 19</text>
        <text x="0" y="44" class="term-line tl3"><tspan class="term-dim">▸ build  </tspan>Storage Engines · AST Graphs · 3D Viz</text>
        <text x="0" y="66" class="term-line tl4"><tspan class="term-dim">▸ pulse  </tspan><tspan class="term-ok">{total_contribs}</tspan> yearly contributions · <tspan fill="#F59E0B">shipping daily</tspan> <tspan fill="#38BDF8" class="cursor">█</tspan></text>
      </g>
    </g>
  </g>

  <!-- Crisp outer border -->
  <rect x="1" y="1" width="1118" height="358" rx="18" stroke="#26303D" stroke-width="1.2" fill="none"/>
</svg>"""


# ---------------------------------------------------------------------------
# 2. ACTION DOCK PILL BUTTONS (5 x 208x44)
# ---------------------------------------------------------------------------
def build_action_button(label: str, sub: str, accent: str, icon_svg: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="212" height="48" viewBox="0 0 212 48" fill="none">
  <title>{escape(label)} — {escape(sub)}</title>
  <defs>
    <linearGradient id="shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
      <animate attributeName="x1" values="-120%;220%" dur="4.8s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="-20%;320%" dur="4.8s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="bclip"><rect x="1" y="1" width="210" height="46" rx="11"/></clipPath>
  </defs>
  <g clip-path="url(#bclip)">
    <rect x="1" y="1" width="210" height="46" rx="11" fill="#0E131B"/>
    <rect x="1" y="1" width="210" height="46" rx="11" fill="url(#shimmer)"/>
    <rect x="1" y="1" width="4" height="46" fill="{accent}"/>
    <g transform="translate(18, 12)">{icon_svg}</g>
    <text x="50" y="21" font-family="{SANS}" font-size="13" font-weight="700" fill="#F0F6FC">{escape(label)}</text>
    <text x="50" y="36" font-family="{MONO}" font-size="10" fill="#8B949E">{escape(sub)}</text>
    <text x="192" y="29" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="{accent}">↗</text>
  </g>
  <rect x="1" y="1" width="210" height="46" rx="11" stroke="#242E3D" stroke-width="1.2" fill="none"/>
</svg>"""


# ---------------------------------------------------------------------------
# 3. SIX BESPOKE ANIMATED PROJECT BENTO CARDS (548 x 244 each)
# ---------------------------------------------------------------------------
def wrap_project_card(
    title: str,
    tag: str,
    accent: str,
    desc1: str,
    desc2: str,
    pills: list[str],
    cta: str,
    stage_svg: str,
    extra_defs: str = "",
    extra_css: str = "",
) -> str:
    pill_nodes = []
    px = 24
    for p in pills:
        w = max(52, len(p) * 7.2 + 18)
        pill_nodes.append(
            f'<rect x="{px:.0f}" y="160" width="{w:.0f}" height="23" rx="6" fill="#141B25" stroke="#263142" stroke-width="1"/>'
            f'<text x="{px + w/2:.1f}" y="175" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="600" fill="#C9D1D9">{escape(p)}</text>'
        )
        px += w + 7

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="548" height="244" viewBox="0 0 548 244" fill="none">
  <title>{escape(title)} — {escape(tag)}</title>
  <defs>
    <linearGradient id="topGlow" x1="0" y1="0" x2="548" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="{accent}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="spot" cx="0.78" cy="0.45" r="0.52">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cardClip"><rect x="1" y="1" width="546" height="242" rx="16"/></clipPath>
    {extra_defs}
  </defs>
  <style>
    .ctitle {{ font-family: {SANS}; font-size: 25px; font-weight: 800; letter-spacing: -0.5px; fill: #F0F6FC; }}
    .cdesc {{ font-family: {SANS}; font-size: 13.5px; fill: #9BA6B4; }}
    .ctag {{ font-family: {MONO}; font-size: 10px; font-weight: 700; letter-spacing: 0.9px; fill: {accent}; }}
    .ccta {{ font-family: {MONO}; font-size: 11px; font-weight: 700; letter-spacing: 0.6px; fill: {accent}; }}
    {extra_css}
  </style>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="548" height="244" fill="#0C1017"/>
    <rect x="0" y="0" width="548" height="244" fill="url(#spot)"/>
    <rect x="0" y="0" width="548" height="2.5" fill="url(#topGlow)"/>

    <!-- Left Info Column -->
    <g>
      <rect x="24" y="24" width="{len(tag)*6.8 + 26:.0f}" height="22" rx="11" fill="#131922" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>
      <circle cx="36" cy="35" r="3" fill="{accent}"/>
      <text x="45" y="38.5" class="ctag">{escape(tag)}</text>

      <text x="24" y="84" class="ctitle">{escape(title)}</text>
      <text x="24" y="114" class="cdesc">{escape(desc1)}</text>
      <text x="24" y="135" class="cdesc">{escape(desc2)}</text>

      {"".join(pill_nodes)}

      <text x="24" y="216" class="ccta">{escape(cta)}</text>
    </g>

    <!-- Right Animated Visual Micro-Simulation Stage -->
    <g transform="translate(304, 24)">
      <rect x="0" y="0" width="220" height="196" rx="12" fill="#080B10" stroke="#1E2734" stroke-width="1.2"/>
      {stage_svg}
    </g>
  </g>
  <rect x="1" y="1" width="546" height="242" rx="16" stroke="#222B38" stroke-width="1.2" fill="none"/>
</svg>"""


def build_card_axiom() -> str:
    extra_defs = """
    <path id="axSup" d="M 38 66 L 108 66 L 178 66"/>
    <path id="axCau" d="M 38 134 C 76 134, 82 66, 108 66 C 140 66, 145 134, 178 134"/>
    """
    extra_css = """
    @keyframes axPulse { 0%,100% { stroke-opacity: 0.45; } 50% { stroke-opacity: 1; } }
    .axn { animation: axPulse 2.6s ease-in-out infinite; }
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="9" fill="#6E7681" letter-spacing="0.8">CAUSAL HYPER-FABRIC</text>
      <use href="#axSup" stroke="#F59E0B" stroke-width="2" stroke-opacity="0.45" fill="none"/>
      <use href="#axCau" stroke="#38BDF8" stroke-width="1.6" stroke-dasharray="4 3" stroke-opacity="0.55" fill="none"/>

      <!-- Animated packets -->
      <circle r="4" fill="#F59E0B"><animateMotion dur="2.6s" repeatCount="indefinite" begin="-0.7s"><mpath href="#axSup"/></animateMotion></circle>
      <circle r="3.5" fill="#38BDF8"><animateMotion dur="3.4s" repeatCount="indefinite" begin="-1.5s"><mpath href="#axCau"/></animateMotion></circle>

      <!-- Nodes -->
      <g class="axn">
        <circle cx="38" cy="66" r="14" fill="#18130D" stroke="#F59E0B" stroke-width="1.6"/>
        <text x="38" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#FDE68A">A1</text>

        <circle cx="108" cy="66" r="16" fill="#1B150E" stroke="#F59E0B" stroke-width="2"/>
        <text x="108" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#FDE68A">A2</text>

        <circle cx="178" cy="66" r="14" fill="#18130D" stroke="#F59E0B" stroke-width="1.6"/>
        <text x="178" y="70" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#FDE68A">A3</text>

        <circle cx="38" cy="134" r="13" fill="#0E1722" stroke="#38BDF8" stroke-width="1.5"/>
        <text x="38" y="138" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="#BAE6FD">E0</text>

        <circle cx="178" cy="134" r="13" fill="#0E1722" stroke="#38BDF8" stroke-width="1.5"/>
        <text x="178" y="138" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="#BAE6FD">E1</text>
      </g>

      <!-- Legend -->
      <line x1="16" y1="176" x2="34" y2="176" stroke="#F59E0B" stroke-width="2"/>
      <text x="40" y="179" font-family="{MONO}" font-size="9" fill="#9BA6B4">supersedes</text>
      <line x1="114" y1="176" x2="132" y2="176" stroke="#38BDF8" stroke-width="1.8" stroke-dasharray="3 2"/>
      <text x="138" y="179" font-family="{MONO}" font-size="9" fill="#9BA6B4">causes</text>
    """
    return wrap_project_card(
        title="Axiom",
        tag="STORAGE ENGINE",
        accent=AMBER,
        desc1="Causal hyper-fabric database built in",
        desc2="Rust with immutable dual-history facts.",
        pills=["Rust", "BTree", "Causal DAG"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        extra_defs=extra_defs,
        extra_css=extra_css,
    )


def build_card_nous() -> str:
    extra_css = """
    @keyframes sweepX { 0% { transform: translateX(0px); opacity: 0; } 15% { opacity: 0.7; } 85% { opacity: 0.7; } 100% { transform: translateX(194px); opacity: 0; } }
    .radar { animation: sweepX 3.4s linear infinite; }
    @keyframes blast1 { 0%,100% { stroke-opacity: 0.4; } 30% { stroke-opacity: 1; } }
    @keyframes blast2 { 0%,20%,100% { stroke-opacity: 0.35; } 55% { stroke-opacity: 1; } }
    @keyframes blast3 { 0%,45%,100% { stroke-opacity: 0.35; } 80% { stroke-opacity: 1; } }
    .b1 { animation: blast1 3s ease-in-out infinite; }
    .b2 { animation: blast2 3s ease-in-out infinite; }
    .b3 { animation: blast3 3s ease-in-out infinite; }
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="9" fill="#6E7681" letter-spacing="0.8">AST IMPACT BLAST RADIUS</text>
      <!-- Sweeping vertical analyzer beam -->
      <rect x="12" y="34" width="2" height="142" fill="#A78BFA" class="radar"/>

      <!-- Reverse dependency edges -->
      <path d="M 152 104 L 112 104" stroke="#A78BFA" stroke-width="1.8" class="b2"/>
      <path d="M 78 104 C 58 104, 58 64, 44 64" stroke="#A78BFA" stroke-width="1.8" fill="none" class="b3"/>
      <path d="M 78 104 C 58 104, 58 144, 44 144" stroke="#A78BFA" stroke-width="1.8" fill="none" class="b3"/>

      <!-- Root edited file: money.ts -->
      <rect x="148" y="88" width="58" height="32" rx="7" fill="#1D1631" stroke="#A78BFA" stroke-width="1.8" class="b1"/>
      <text x="177" y="107" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="700" fill="#EDE9FE">money.ts</text>

      <!-- Middle file: cart.ts -->
      <rect x="76" y="88" width="52" height="32" rx="7" fill="#151424" stroke="#C4B5FD" stroke-width="1.4" class="b2"/>
      <text x="102" y="107" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="600" fill="#DDD6FE">cart.ts</text>

      <!-- Downstream impacted files -->
      <rect x="12" y="48" width="60" height="30" rx="7" fill="#161423" stroke="#FB7185" stroke-width="1.3" class="b3"/>
      <text x="42" y="66" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="600" fill="#FECDD3">checkout</text>

      <rect x="12" y="128" width="60" height="30" rx="7" fill="#161423" stroke="#FB7185" stroke-width="1.3" class="b3"/>
      <text x="42" y="146" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="600" fill="#FECDD3">receipt</text>

      <text x="14" y="182" font-family="{MONO}" font-size="9" fill="#A78BFA">● 3 impacted nodes traced</text>
    """
    return wrap_project_card(
        title="Nous",
        tag="CODE INTELLIGENCE",
        accent=VIOLET,
        desc1="Static AST analysis & dependency graph",
        desc2="platform mapping change blast radius.",
        pills=["Python", "FastAPI", "React 19"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        extra_css=extra_css,
    )


def build_card_myos() -> str:
    extra_defs = """
    <linearGradient id="osWall" x1="0" y1="0" x2="196" y2="146" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0B2239"/>
      <stop offset="50%" stop-color="#111C38"/>
      <stop offset="100%" stop-color="#0B1524"/>
    </linearGradient>
    """
    extra_css = """
    @keyframes floatWin { 0%,100% { transform: translateY(0px); } 50% { transform: translateY(-3px); } }
    .fwin { animation: floatWin 4s ease-in-out infinite; }
    """
    stage = f"""
      <!-- Mini OS Desktop Display -->
      <rect x="12" y="14" width="196" height="148" rx="9" fill="url(#osWall)" stroke="#233750" stroke-width="1"/>
      <!-- Top menu bar -->
      <rect x="12" y="14" width="196" height="18" rx="4" fill="#0B1018" fill-opacity="0.88"/>
      <text x="20" y="26" font-family="{MONO}" font-size="8" font-weight="700" fill="#38BDF8">ONYX OS</text>
      <text x="200" y="26" text-anchor="end" font-family="{MONO}" font-size="8" fill="#8B949E">60 FPS</text>

      <!-- Floating Window 1: Audio / Shell -->
      <g transform="translate(20, 40)">
        <g class="fwin">
          <rect x="0" y="0" width="108" height="66" rx="7" fill="#0E141E" fill-opacity="0.94" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="1"/>
          <circle cx="10" cy="10" r="2.3" fill="#FF5F56"/>
          <circle cx="18" cy="10" r="2.3" fill="#FFBD2E"/>
          <circle cx="26" cy="10" r="2.3" fill="#27C93F"/>
          <text x="10" y="29" font-family="{MONO}" font-size="8" fill="#7DD3FC">&gt; mount /idb</text>
          <text x="10" y="42" font-family="{MONO}" font-size="8" fill="#9BA6B4">web-audio: ok</text>
          <text x="10" y="55" font-family="{MONO}" font-size="8" fill="#34D399">gpu: active</text>
        </g>
      </g>

      <!-- Floating Window 2: SMIL Web Audio Equalizer -->
      <g transform="translate(120, 78)">
        <rect x="0" y="0" width="80" height="46" rx="7" fill="#101826" stroke="#304157" stroke-width="1"/>
        <rect x="11" y="20" width="7" height="16" rx="2" fill="#38BDF8">
          <animate attributeName="height" values="10;26;10" dur="1.1s" repeatCount="indefinite"/>
          <animate attributeName="y" values="28;12;28" dur="1.1s" repeatCount="indefinite"/>
        </rect>
        <rect x="24" y="14" width="7" height="22" rx="2" fill="#60A5FA">
          <animate attributeName="height" values="24;10;24" dur="0.95s" repeatCount="indefinite"/>
          <animate attributeName="y" values="14;28;14" dur="0.95s" repeatCount="indefinite"/>
        </rect>
        <rect x="37" y="10" width="7" height="28" rx="2" fill="#A78BFA">
          <animate attributeName="height" values="14;28;14" dur="1.25s" repeatCount="indefinite"/>
          <animate attributeName="y" values="24;10;24" dur="1.25s" repeatCount="indefinite"/>
        </rect>
        <rect x="50" y="16" width="7" height="20" rx="2" fill="#38BDF8">
          <animate attributeName="height" values="22;9;22" dur="1.05s" repeatCount="indefinite"/>
          <animate attributeName="y" values="16;29;16" dur="1.05s" repeatCount="indefinite"/>
        </rect>
        <rect x="63" y="14" width="7" height="22" rx="2" fill="#34D399">
          <animate attributeName="height" values="12;25;12" dur="1.15s" repeatCount="indefinite"/>
          <animate attributeName="y" values="26;13;26" dur="1.15s" repeatCount="indefinite"/>
        </rect>
      </g>

      <!-- Dock -->
      <rect x="52" y="138" width="116" height="18" rx="6" fill="#0A0E15" fill-opacity="0.92" stroke="#29384D" stroke-width="1"/>
      <rect x="64" y="142" width="10" height="10" rx="3" fill="#38BDF8"/>
      <rect x="82" y="142" width="10" height="10" rx="3" fill="#A78BFA"/>
      <rect x="100" y="142" width="10" height="10" rx="3" fill="#34D399"/>
      <rect x="118" y="142" width="10" height="10" rx="3" fill="#F59E0B"/>
      <rect x="136" y="142" width="10" height="10" rx="3" fill="#FB7185"/>

      <text x="14" y="182" font-family="{MONO}" font-size="9" fill="#38BDF8">● os-onyx.vercel.app</text>
    """
    return wrap_project_card(
        title="MyOs",
        tag="LIVE WEB OS",
        accent=CYAN,
        desc1="Hardware-accelerated browser desktop OS",
        desc2="with Web Audio, IndexedDB & windowing.",
        pills=["React 19", "TypeScript", "Motion"],
        cta="LAUNCH LIVE OS ↗",
        stage_svg=stage,
        extra_defs=extra_defs,
        extra_css=extra_css,
    )


def build_card_algora() -> str:
    extra_css = """
    @keyframes scanBar { 0% { transform: translateX(0px); } 100% { transform: translateX(154px); } }
    .sbar { animation: scanBar 2.8s steps(8) infinite; }
    """
    bar_specs = [
        (22, "#2DD4BF", 42, 86, "2.6s"),
        (44, "#34D399", 92, 34, "2.2s"),
        (66, "#38BDF8", 64, 100, "2.9s"),
        (88, "#34D399", 30, 76, "2.4s"),
        (110, "#10B981", 84, 46, "2.7s"),
        (132, "#38BDF8", 58, 96, "2.3s"),
        (154, "#34D399", 94, 38, "2.8s"),
        (176, "#6EE7B7", 40, 82, "2.5s"),
    ]
    bars_svg = []
    for bx, col, h1, h2, dur in bar_specs:
        y1 = 154 - h1
        y2 = 154 - h2
        bars_svg.append(
            f'<rect x="{bx}" y="{y1}" width="14" height="{h1}" rx="3" fill="{col}">'
            f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y1};{y2};{y1}" dur="{dur}" repeatCount="indefinite"/>'
            f'</rect>'
        )
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="9" fill="#6E7681" letter-spacing="0.8">57 ALGORITHMS · 2D + 3D</text>
      <!-- Subtle horizontal chart grid -->
      <line x1="14" y1="54" x2="206" y2="54" stroke="#18222C" stroke-width="1"/>
      <line x1="14" y1="88" x2="206" y2="88" stroke="#18222C" stroke-width="1"/>
      <line x1="14" y1="122" x2="206" y2="122" stroke="#18222C" stroke-width="1"/>
      <line x1="14" y1="154" x2="206" y2="154" stroke="#24313D" stroke-width="1"/>

      <!-- Active sweep highlight -->
      <rect x="20" y="42" width="18" height="112" rx="3" fill="#34D399" fill-opacity="0.14" class="sbar"/>

      <!-- Animated Sorting Bars (SMIL) -->
      {"".join(bars_svg)}

      <text x="14" y="182" font-family="{MONO}" font-size="9" fill="#34D399">● algora-engine.vercel.app</text>
    """
    return wrap_project_card(
        title="Algora",
        tag="LIVE 3D ENGINE",
        accent=EMERALD,
        desc1="Interactive visualizer for 57 CS algorithms",
        desc2="with 60fps SVG, Three.js & 5-lang sync.",
        pills=["TypeScript", "Three.js", "60fps SVG"],
        cta="LAUNCH VISUALIZER ↗",
        stage_svg=stage,
        extra_css=extra_css,
    )


def build_card_vaultix() -> str:
    extra_defs = """
    <path id="vIn1" d="M 58 54 C 76 54, 78 96, 86 96"/>
    <path id="vIn2" d="M 58 136 C 76 136, 78 96, 86 96"/>
    <path id="vOut" d="M 134 96 L 158 96"/>
    """
    extra_css = """
    @keyframes prismGlow { 0%,100% { fill-opacity: 0.16; } 50% { fill-opacity: 0.42; } }
    .prism { animation: prismGlow 2.4s ease-in-out infinite; }
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="9" fill="#6E7681" letter-spacing="0.8">SHA-256 DEDUPLICATION</text>

      <!-- Duplicate input file tiles -->
      <rect x="14" y="38" width="44" height="32" rx="6" fill="#131B28" stroke="#60A5FA" stroke-width="1.2"/>
      <text x="36" y="57" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#BFDBFE">v1.pdf</text>

      <rect x="14" y="120" width="44" height="32" rx="6" fill="#131B28" stroke="#60A5FA" stroke-width="1.2"/>
      <text x="36" y="139" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#BFDBFE">copy</text>

      <!-- Flow paths -->
      <use href="#vIn1" stroke="#60A5FA" stroke-width="1.6" stroke-opacity="0.45" fill="none"/>
      <use href="#vIn2" stroke="#60A5FA" stroke-width="1.6" stroke-opacity="0.45" fill="none"/>
      <use href="#vOut" stroke="#34D399" stroke-width="2" stroke-opacity="0.6" fill="none"/>

      <!-- Animated hash packets -->
      <circle r="3.5" fill="#60A5FA"><animateMotion dur="2.2s" repeatCount="indefinite" begin="-0.6s"><mpath href="#vIn1"/></animateMotion></circle>
      <circle r="3.5" fill="#60A5FA"><animateMotion dur="2.2s" repeatCount="indefinite" begin="-1.3s"><mpath href="#vIn2"/></animateMotion></circle>
      <circle r="4" fill="#34D399"><animateMotion dur="1.8s" repeatCount="indefinite" begin="-0.4s"><mpath href="#vOut"/></animateMotion></circle>

      <!-- Central SHA-256 Hash Prism -->
      <polygon points="108,68 134,96 108,124 82,96" fill="#60A5FA" stroke="#93C5FD" stroke-width="1.6" class="prism"/>
      <text x="108" y="99" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="700" fill="#EFF6FF">SHA</text>

      <!-- Single Deduplicated Vault Shard -->
      <rect x="158" y="72" width="48" height="48" rx="9" fill="#0F201B" stroke="#34D399" stroke-width="1.6"/>
      <text x="182" y="94" text-anchor="middle" font-family="{MONO}" font-size="8.5" font-weight="700" fill="#A7F3D0">1x</text>
      <text x="182" y="108" text-anchor="middle" font-family="{MONO}" font-size="7.5" fill="#6EE7B7">SHARD</text>

      <text x="14" y="182" font-family="{MONO}" font-size="9" fill="#60A5FA">● 0 duplicate bytes stored</text>
    """
    return wrap_project_card(
        title="Vaultix",
        tag="CLOUD STORAGE",
        accent=BLUE,
        desc1="Content-addressed cloud storage engine",
        desc2="with SHA-256 dedup & safe rollbacks.",
        pills=["Python", "SHA-256", "APIs"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        extra_defs=extra_defs,
        extra_css=extra_css,
    )


def build_card_mockforge() -> str:
    extra_css = """
    @keyframes typeW { 0%,100% { width: 22px; } 50% { width: 58px; } }
    @keyframes typeW2 { 0%,100% { width: 48px; } 50% { width: 26px; } }
    @keyframes ping { 0% { r: 4; opacity: 0.9; } 100% { r: 16; opacity: 0; } }
    .tw1 { animation: typeW 2.6s ease-in-out infinite; }
    .tw2 { animation: typeW2 2.2s ease-in-out infinite; }
    .mping { animation: ping 1.8s ease-out infinite; }
    """
    stage = f"""
      <text x="14" y="22" font-family="{MONO}" font-size="9" fill="#6E7681" letter-spacing="0.8">MULTIPLAYER CODE ARENA</text>

      <!-- Player 1 Editor -->
      <rect x="14" y="38" width="84" height="114" rx="8" fill="#131620" stroke="#FB7185" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="22" y="53" font-family="{MONO}" font-size="8" font-weight="700" fill="#FDA4AF">P1 · DEV</text>
      <rect x="22" y="64" width="54" height="5" rx="2" fill="#38BDF8" fill-opacity="0.7"/>
      <rect x="22" y="76" width="38" height="5" rx="2" fill="#FB7185" class="tw1"/>
      <rect x="22" y="88" width="60" height="5" rx="2" fill="#6E7681"/>
      <rect x="22" y="100" width="44" height="5" rx="2" fill="#34D399" class="tw2"/>
      <rect x="22" y="112" width="50" height="5" rx="2" fill="#6E7681"/>
      <text x="22" y="140" font-family="{MONO}" font-size="8" fill="#34D399">PASS 12/12</text>

      <!-- Player 2 Editor -->
      <rect x="122" y="38" width="84" height="114" rx="8" fill="#131620" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="130" y="53" font-family="{MONO}" font-size="8" font-weight="700" fill="#7DD3FC">P2 · AI</text>
      <rect x="130" y="64" width="48" height="5" rx="2" fill="#A78BFA" fill-opacity="0.8"/>
      <rect x="130" y="76" width="52" height="5" rx="2" fill="#38BDF8" class="tw2"/>
      <rect x="130" y="88" width="40" height="5" rx="2" fill="#6E7681"/>
      <rect x="130" y="100" width="56" height="5" rx="2" fill="#F59E0B" class="tw1"/>
      <rect x="130" y="112" width="44" height="5" rx="2" fill="#6E7681"/>
      <text x="130" y="140" font-family="{MONO}" font-size="8" fill="#38BDF8">SYNC 18ms</text>

      <!-- Central WebRTC sync beacon -->
      <circle cx="110" cy="95" r="4" fill="none" stroke="#FB7185" stroke-width="1.5" class="mping"/>
      <circle cx="110" cy="95" r="5" fill="#FB7185"/>

      <text x="14" y="182" font-family="{MONO}" font-size="9" fill="#FB7185">● WebRTC + Socket.IO Live</text>
    """
    return wrap_project_card(
        title="MockForge",
        tag="AI ARENA · WEBRTC",
        accent=ROSE,
        desc1="AI technical interview simulator, code",
        desc2="sandbox & real-time multiplayer arena.",
        pills=["JavaScript", "React", "WebRTC"],
        cta="EXPLORE REPOSITORY ↗",
        stage_svg=stage,
        extra_css=extra_css,
    )


# ---------------------------------------------------------------------------
# 4. ANIMATED ENGINEERING PILLARS RIBBON (1120 x 168)
# ---------------------------------------------------------------------------
def build_pillars() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="168" viewBox="0 0 1120 168" fill="none">
  <title>Engineering Focus Pillars — Dhyanesh S</title>
  <style>
    .num {{ font-family: {MONO}; font-size: 11px; font-weight: 700; letter-spacing: 1px; }}
    .hdr {{ font-family: {SANS}; font-size: 17px; font-weight: 700; fill: #F0F6FC; }}
    .body {{ font-family: {SANS}; font-size: 13px; fill: #9BA6B4; }}
    @keyframes spinSlow {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes pulseOp {{ 0%,100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    .rot {{ transform-box: fill-box; transform-origin: center; animation: spinSlow 14s linear infinite; }}
    .po1 {{ animation: pulseOp 2.8s ease-in-out infinite 0s; }}
    .po2 {{ animation: pulseOp 2.8s ease-in-out infinite 0.9s; }}
    .po3 {{ animation: pulseOp 2.8s ease-in-out infinite 1.8s; }}
  </style>

  <!-- Pillar 1 -->
  <g transform="translate(0, 0)">
    <rect x="1" y="1" width="358" height="166" rx="14" fill="#0C1017" stroke="#222B38" stroke-width="1.2"/>
    <rect x="1" y="1" width="358" height="2" rx="1" fill="#F59E0B" fill-opacity="0.75"/>
    <g transform="translate(296, 26)">
      <circle cx="20" cy="20" r="18" stroke="#F59E0B" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="6 4" class="rot"/>
      <circle cx="20" cy="20" r="6" fill="#F59E0B" class="po1"/>
    </g>
    <text x="24" y="34" class="num" fill="#F59E0B">01 // SYSTEMS</text>
    <text x="24" y="66" class="hdr">Storage &amp; Distributed Backends</text>
    <text x="24" y="96" class="body">Immutable assertions, SHA-256 CAS</text>
    <text x="24" y="116" class="body">deduplication, Redis leases &amp; Postgres locks.</text>
    <text x="24" y="146" font-family="{MONO}" font-size="11" fill="#6E7681">Axiom · Vaultix · Praxis</text>
  </g>

  <!-- Pillar 2 -->
  <g transform="translate(380, 0)">
    <rect x="1" y="1" width="358" height="166" rx="14" fill="#0C1017" stroke="#222B38" stroke-width="1.2"/>
    <rect x="1" y="1" width="358" height="2" rx="1" fill="#A78BFA" fill-opacity="0.75"/>
    <g transform="translate(296, 26)">
      <rect x="4" y="4" width="32" height="32" rx="8" stroke="#A78BFA" stroke-opacity="0.4" stroke-width="1.5" class="rot"/>
      <circle cx="20" cy="20" r="6" fill="#A78BFA" class="po2"/>
    </g>
    <text x="24" y="34" class="num" fill="#A78BFA">02 // TOOLING</text>
    <text x="24" y="66" class="hdr">Code Intelligence &amp; Automation</text>
    <text x="24" y="96" class="body">Tree-sitter AST parsing, dependency graphs,</text>
    <text x="24" y="116" class="body">and production data pipelines at MAA.</text>
    <text x="24" y="146" font-family="{MONO}" font-size="11" fill="#6E7681">Nous · Workflow Pipelines · AST</text>
  </g>

  <!-- Pillar 3 -->
  <g transform="translate(760, 0)">
    <rect x="1" y="1" width="358" height="166" rx="14" fill="#0C1017" stroke="#222B38" stroke-width="1.2"/>
    <rect x="1" y="1" width="358" height="2" rx="1" fill="#38BDF8" fill-opacity="0.75"/>
    <g transform="translate(296, 26)">
      <polygon points="20,2 36,11 36,29 20,38 4,29 4,11" stroke="#38BDF8" stroke-opacity="0.4" stroke-width="1.5" class="rot"/>
      <circle cx="20" cy="20" r="6" fill="#38BDF8" class="po3"/>
    </g>
    <text x="24" y="34" class="num" fill="#38BDF8">03 // INTERACTIVE</text>
    <text x="24" y="66" class="hdr">60fps Engines &amp; Web Platforms</text>
    <text x="24" y="96" class="body">Browser OS interfaces, Three.js algorithm</text>
    <text x="24" y="116" class="body">visualizers &amp; real-time WebRTC arenas.</text>
    <text x="24" y="146" font-family="{MONO}" font-size="11" fill="#6E7681">MyOs · Algora · MockForge</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# 5. ANIMATED TECH STACK MATRIX (1120 x 296)
# ---------------------------------------------------------------------------
def build_stack(icons: dict[str, dict[str, str]]) -> str:
    groups = [
        ("LANGUAGES", AMBER, ["Rust", "Python", "TypeScript", "JavaScript", "SQL"]),
        ("BACKEND & DATA", CYAN, ["FastAPI", "Node.js", "PostgreSQL", "Redis", "SQLite"]),
        ("FRONTEND & UI", VIOLET, ["React", "Next.js", "Tailwind CSS", "Flutter", "HTML5"]),
        ("INFRA & DEVOPS", EMERALD, ["Docker", "Linux", "Git", "GitHub", "Vercel"]),
    ]

    tiles = []
    # 2x2 quadrant layout
    quad_coords = [(20, 20), (570, 20), (20, 158), (570, 158)]
    delay_idx = 0
    for (qx, qy), (gtitle, accent, items) in zip(quad_coords, groups):
        tiles.append(
            f'<rect x="{qx}" y="{qy}" width="530" height="122" rx="12" fill="#0A0E14" stroke="#1E2734" stroke-width="1"/>'
            f'<circle cx="{qx+18}" cy="{qy+22}" r="3.5" fill="{accent}"/>'
            f'<text x="{qx+30}" y="{qy+26}" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1" fill="{accent}">{escape(gtitle)}</text>'
        )
        for i, name in enumerate(items):
            tx = qx + 14 + i * 101
            ty = qy + 40
            icon = icons.get(name, {"color": accent, "path": "M12 2L2 22h20L12 2z"})
            short = "Tailwind" if name == "Tailwind CSS" else name
            delay = (delay_idx * 0.22) % 4.4
            delay_idx += 1
            tiles.append(
                f'<g class="tile" style="animation-delay:{delay:.2f}s">'
                f'<rect x="{tx}" y="{ty}" width="93" height="68" rx="9" fill="#121822" stroke="#222C3B" stroke-width="1"/>'
                f'<g transform="translate({tx+34.5:.1f}, {ty+12}) scale(1.0)" fill="{icon["color"]}"><path d="{icon["path"]}"/></g>'
                f'<text x="{tx+46.5:.1f}" y="{ty+55}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="600" fill="#DDE5EE">{escape(short)}</text>'
                f'</g>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="300" viewBox="0 0 1120 300" fill="none">
  <title>Tech Stack Matrix — Dhyanesh S</title>
  <style>
    @keyframes tileGlow {{
      0%, 82%, 100% {{ opacity: 0.9; }}
      91% {{ opacity: 1; }}
    }}
    @keyframes sweepLine {{
      0% {{ transform: translateX(-120px); opacity: 0; }}
      20% {{ opacity: 0.6; }}
      80% {{ opacity: 0.6; }}
      100% {{ transform: translateX(1240px); opacity: 0; }}
    }}
    .tile {{ animation: tileGlow 4.4s ease-in-out infinite; }}
    .sweeper {{ animation: sweepLine 7s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="stSweep" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="stClip"><rect x="1" y="1" width="1118" height="298" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#stClip)">
    <rect x="0" y="0" width="1120" height="300" fill="#0C1017"/>
    <rect x="0" y="0" width="120" height="2.5" fill="url(#stSweep)" class="sweeper"/>
    {"".join(tiles)}
  </g>
  <rect x="1" y="1" width="1118" height="298" rx="16" stroke="#222B38" stroke-width="1.2" fill="none"/>
</svg>"""


# ---------------------------------------------------------------------------
# 6. LIVE ANIMATED TELEMETRY DASHBOARD (1120 x 360)
# ---------------------------------------------------------------------------
def build_telemetry(stats: dict) -> str:
    weekly = stats["weekly_26"]
    max_w = max(weekly) if max(weekly) > 0 else 1
    langs = stats["langs"]
    total_bytes = sum(v for _, v, _ in langs) or 1

    # Weekly bar chart + glowing spline overlay (x: 32..656, y: 170..308)
    bars = []
    pts = []
    bar_base_y = 306
    chart_h = 114
    for i, val in enumerate(weekly):
        bx = 34 + i * 24
        bh = max(4.0, chart_h * val / max_w)
        by = bar_base_y - bh
        is_peak = val == max_w
        fill = "#38BDF8" if is_peak else ("#2563EB" if val > max_w * 0.45 else ("#1E3A5F" if val > 0 else "#18202A"))
        delay = i * 0.04
        bars.append(
            f'<rect x="{bx}" y="{by:.1f}" width="15" height="{bh:.1f}" rx="3.5" fill="{fill}">'
            f'<animate attributeName="opacity" values="0.65;1;0.65" dur="{2.8 + (i%5)*0.4:.1f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
        pts.append(f"{bx + 7.5:.1f},{by:.1f}")

    polyline = " ".join(pts)
    date_labels = stats["week_labels"]

    # Language stacked bar + legend (x: 696..1084)
    lang_palette = [CYAN, AMBER, EMERALD, VIOLET, ROSE, BLUE]
    seg_x = 696.0
    bar_w = 388.0
    lang_segs = []
    lang_legend = []
    for idx, (lname, lbytes, _lcol) in enumerate(langs[:6]):
        frac = lbytes / total_bytes
        sw = max(4.0, bar_w * frac)
        col = lang_palette[idx % len(lang_palette)]
        lang_segs.append(
            f'<rect x="{seg_x:.1f}" y="198" width="{max(sw - 2.5, 2):.1f}" height="14" rx="4" fill="{col}"/>'
        )
        seg_x += sw
        col_i = idx % 2
        row_i = idx // 2
        lx = 696 + col_i * 198
        ly = 242 + row_i * 30
        lang_legend.append(
            f'<circle cx="{lx+6}" cy="{ly-4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx+18}" y="{ly}" font-family="{SANS}" font-size="13" font-weight="600" fill="#E6EDF3">{escape(lname)}</text>'
            f'<text x="{lx+174}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#8B949E">{frac*100:.1f}%</text>'
        )

    kpis = [
        (str(stats["total_contribs"]), "YEARLY CONTRIBUTIONS", CYAN),
        (str(stats["total_commits"]), "COMMITS SHIPPED", EMERALD),
        (f'{stats["longest_streak"]}d', "LONGEST STREAK (26W)", AMBER),
        (str(max_w), "PEAK WEEK OUTPUT", VIOLET),
    ]
    kpi_svg = []
    for i, (val, lbl, col) in enumerate(kpis):
        kx = 24 + i * 272
        kpi_svg.append(
            f'<rect x="{kx}" y="60" width="256" height="78" rx="11" fill="#101620" stroke="#1F2937" stroke-width="1"/>'
            f'<rect x="{kx}" y="60" width="4" height="78" rx="2" fill="{col}"/>'
            f'<text x="{kx+20}" y="102" font-family="{SANS}" font-size="32" font-weight="800" fill="#F0F6FC">{escape(val)}</text>'
            f'<text x="{kx+20}" y="124" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="0.8" fill="{col}">{escape(lbl)}</text>'
        )

    updated = datetime.now(timezone.utc).strftime("%d %b %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="356" viewBox="0 0 1120 356" fill="none">
  <title>Live GitHub Telemetry &amp; Code DNA — Dhyanesh2603</title>
  <style>
    @keyframes dotPulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .live {{ animation: dotPulse 1.8s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="1118" height="354" rx="16" fill="#0C1017" stroke="#222B38" stroke-width="1.2"/>

  <!-- Header -->
  <circle cx="32" cy="32" r="4.5" fill="#34D399" class="live"/>
  <text x="46" y="36" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.2" fill="#E6EDF3">LIVE GITHUB TELEMETRY · 26-WEEK PULSE</text>
  <text x="1088" y="36" text-anchor="end" font-family="{MONO}" font-size="11" fill="#6E7681">AUTO-SYNCED · {updated}</text>

  <!-- 4 KPI Cards -->
  {"".join(kpi_svg)}

  <!-- Left Panel: Weekly Contribution Pulse -->
  <rect x="24" y="156" width="644" height="176" rx="12" fill="#090D12" stroke="#1C2430" stroke-width="1"/>
  <text x="40" y="180" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="0.9" fill="#8B949E">WEEKLY VELOCITY (LAST 26 WEEKS)</text>
  <line x1="34" y1="226" x2="652" y2="226" stroke="#161E29" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="34" y1="266" x2="652" y2="266" stroke="#161E29" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="34" y1="306" x2="652" y2="306" stroke="#212B38" stroke-width="1"/>
  {"".join(bars)}
  <polyline points="{polyline}" fill="none" stroke="#7DD3FC" stroke-width="1.5" stroke-opacity="0.55"/>
  <text x="34" y="324" font-family="{MONO}" font-size="9.5" fill="#6E7681">{escape(date_labels[0])}</text>
  <text x="235" y="324" font-family="{MONO}" font-size="9.5" fill="#6E7681">{escape(date_labels[1])}</text>
  <text x="440" y="324" font-family="{MONO}" font-size="9.5" fill="#6E7681">{escape(date_labels[2])}</text>
  <text x="652" y="324" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="#38BDF8">{escape(date_labels[3])}</text>

  <!-- Right Panel: Language DNA -->
  <rect x="682" y="156" width="414" height="176" rx="12" fill="#090D12" stroke="#1C2430" stroke-width="1"/>
  <text x="696" y="180" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="0.9" fill="#8B949E">LANGUAGE DNA (PUBLIC REPOS)</text>
  {"".join(lang_segs)}
  {"".join(lang_legend)}
</svg>"""


# ---------------------------------------------------------------------------
# 7. CUSTOM ANIMATED CONTRIBUTION SNAKE (1120 x 190) — Works instantly!
# ---------------------------------------------------------------------------
def build_contrib_snake(stats: dict) -> str:
    weeks = stats["weeks_52"]
    cell = 15
    gap = 4.6
    step = cell + gap
    start_x = 48.0
    start_y = 42.0

    # Color levels in obsidian/cyan/emerald palette
    def cell_fill(c: int) -> str:
        if c == 0:
            return "#141A23"
        if c <= 2:
            return "#0F3D4C"
        if c <= 6:
            return "#0E6B80"
        if c <= 14:
            return "#14B8A6"
        return "#38BDF8"

    rects = []
    # Build serpentine path across the 52x7 grid for the glowing neon snake!
    path_coords: list[tuple[float, float]] = []
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        for d in days:
            di = d["weekday"]
            cx = start_x + wi * step
            cy = start_y + di * step
            c = d["contributionCount"]
            rects.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{cell_fill(c)}"/>'
            )
        # Serpentine waypoints per column (even down, odd up)
        if wi % 2 == 0:
            path_coords.append((start_x + wi * step + cell / 2, start_y + cell / 2))
            path_coords.append((start_x + wi * step + cell / 2, start_y + 6 * step + cell / 2))
        else:
            path_coords.append((start_x + wi * step + cell / 2, start_y + 6 * step + cell / 2))
            path_coords.append((start_x + wi * step + cell / 2, start_y + cell / 2))

    # Build smooth SVG path string for the animated snake
    snake_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in path_coords)

    # 7 trailing snake segments already mid-stride on the track (negative begin = no orphan dot at 0,0!)
    segments = []
    seg_styles = [
        (7.2, "#F0F6FC", "-15.00s"),
        (6.5, "#38BDF8", "-14.84s"),
        (5.9, "#22D3EE", "-14.68s"),
        (5.3, "#34D399", "-14.52s"),
        (4.7, "#10B981", "-14.36s"),
        (4.0, "#A78BFA", "-14.20s"),
        (3.2, "#8B5CF6", "-14.04s"),
    ]
    for radius, col, beg in seg_styles:
        segments.append(
            f'<circle r="{radius}" fill="{col}">'
            f'<animateMotion dur="28s" repeatCount="indefinite" begin="{beg}"><mpath href="#snakeTrack"/></animateMotion>'
            f'</circle>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="202" viewBox="0 0 1120 202" fill="none">
  <title>Animated 52-Week Contribution Grid Snake — Dhyanesh2603</title>
  <defs>
    <path id="snakeTrack" d="{snake_d}"/>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="1" y="1" width="1118" height="200" rx="16" fill="#0C1017" stroke="#222B38" stroke-width="1.2"/>
  <text x="48" y="27" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1" fill="#8B949E">CONTRIBUTION MATRIX · 52 WEEKS · LIVE SNAKE</text>
  <!-- Legend -->
  <g transform="translate(918, 16)">
    <text x="0" y="10" font-family="{MONO}" font-size="9.5" fill="#6E7681">LESS</text>
    <rect x="34" y="1" width="11" height="11" rx="2.5" fill="#141A23"/>
    <rect x="49" y="1" width="11" height="11" rx="2.5" fill="#0F3D4C"/>
    <rect x="64" y="1" width="11" height="11" rx="2.5" fill="#0E6B80"/>
    <rect x="79" y="1" width="11" height="11" rx="2.5" fill="#14B8A6"/>
    <rect x="94" y="1" width="11" height="11" rx="2.5" fill="#38BDF8"/>
    <text x="114" y="10" font-family="{MONO}" font-size="9.5" fill="#6E7681">MORE</text>
  </g>

  <!-- Real 52-week contribution cells -->
  {"".join(rects)}

  <!-- Subtle snake trail guide -->
  <use href="#snakeTrack" stroke="#38BDF8" stroke-opacity="0.06" stroke-width="1.5" fill="none"/>

  <!-- Glowing Animated Snake -->
  <g filter="url(#glow)">
    {"".join(reversed(segments))}
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# 8. SECTION DIVIDER HEADERS (1120 x 36) & ANIMATED FOOTER (1120 x 108)
# ---------------------------------------------------------------------------
def build_section_header(num: str, title: str, right_meta: str, accent: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="36" viewBox="0 0 1120 36" fill="none">
  <title>{escape(title)}</title>
  <rect x="0" y="9" width="32" height="18" rx="5" fill="#121822" stroke="{accent}" stroke-opacity="0.6" stroke-width="1"/>
  <text x="16" y="21.5" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{accent}">{escape(num)}</text>
  <text x="44" y="22.5" font-family="{MONO}" font-size="12.5" font-weight="700" letter-spacing="1.6" fill="#E6EDF3">{escape(title)}</text>
  <line x1="{58 + len(title)*9.5:.0f}" y1="18" x2="{1110 - len(right_meta)*7.4:.0f}" y2="18" stroke="#222B38" stroke-width="1.2"/>
  <text x="1120" y="22" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="0.6" fill="#7D8590">{escape(right_meta)}</text>
</svg>"""


def build_footer() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="108" viewBox="0 0 1120 108" fill="none">
  <title>Dhyanesh S — Let's Build Something Ambitious</title>
  <defs>
    <linearGradient id="fw1" x1="0" y1="0" x2="1120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#A78BFA" stop-opacity="0.1"/>
    </linearGradient>
    <linearGradient id="fw2" x1="0" y1="0" x2="1120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.05"/>
      <stop offset="50%" stop-color="#34D399" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.05"/>
    </linearGradient>
    <clipPath id="fclip"><rect x="1" y="1" width="1118" height="106" rx="16"/></clipPath>
  </defs>
  <style>
    @keyframes waveSlide {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-280px); }}
    }}
    .w1 {{ animation: waveSlide 9s linear infinite; }}
    .w2 {{ animation: waveSlide 13s linear infinite reverse; }}
  </style>
  <g clip-path="url(#fclip)">
    <rect x="0" y="0" width="1120" height="108" fill="#0A0E14"/>
    <path class="w1" d="M 0 74 Q 70 50, 140 74 T 280 74 T 420 74 T 560 74 T 700 74 T 840 74 T 980 74 T 1120 74 T 1260 74 T 1400 74" stroke="url(#fw1)" stroke-width="2" fill="none"/>
    <path class="w2" d="M 0 82 Q 70 98, 140 82 T 280 82 T 420 82 T 560 82 T 700 82 T 840 82 T 980 82 T 1120 82 T 1260 82 T 1400 82" stroke="url(#fw2)" stroke-width="1.6" fill="none"/>
    <text x="560" y="42" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="700" fill="#F0F6FC">Always up for ambitious systems, developer tools &amp; engineering roles.</text>
    <text x="560" y="64" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="#7D8590">DHYANESH2603 · CRAFTED WITH PURE ANIMATED SVG · ZERO THIRD-PARTY BLOAT</text>
  </g>
  <rect x="1" y="1" width="1118" height="106" rx="16" stroke="#222B38" stroke-width="1.2" fill="none"/>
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
    # Pick 4 evenly spaced date labels
    def fmt_date(iso: str) -> str:
        return datetime.fromisoformat(iso).strftime("%d %b")

    week_labels = [
        fmt_date(last_182[0]["date"]),
        fmt_date(last_182[min(60, len(last_182) - 1)]["date"]),
        fmt_date(last_182[min(120, len(last_182) - 1)]["date"]),
        fmt_date(last_182[-1]["date"]),
    ]

    lang_bytes: Counter[str] = Counter()
    lang_colors: dict[str, str] = {}
    repos = user_data["repositories"]["nodes"]
    for repo in repos:
        if repo["name"].lower() == OWNER.lower():
            continue
        for edge in repo["languages"]["edges"]:
            lname = edge["node"]["name"]
            lang_bytes[lname] += edge["size"]
            lang_colors[lname] = edge["node"].get("color") or CYAN

    top5 = lang_bytes.most_common(5)
    other = sum(v for _, v in lang_bytes.most_common()[5:])
    langs = [(k, v, lang_colors[k]) for k, v in top5]
    if other > 0:
        langs.append(("Other", other, "#64748B"))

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
    parser = argparse.ArgumentParser(description="Build animated GitHub profile studio SVGs.")
    parser.add_argument("--cache", type=Path, default=None, help="Optional cached GraphQL JSON file.")
    parser.add_argument("--telemetry-only", action="store_true", help="Only regenerate live telemetry & snake SVGs.")
    args = parser.parse_args()

    user_data = fetch_telemetry(args.cache)
    stats = compute_stats(user_data)

    # Always update data-driven SVGs
    save_svg("hero.svg", build_hero(stats))
    save_svg("telemetry.svg", build_telemetry(stats))
    save_svg("contrib-snake.svg", build_contrib_snake(stats))

    if not args.telemetry_only:
        icons = load_brand_icons()
        save_svg("card-axiom.svg", build_card_axiom())
        save_svg("card-nous.svg", build_card_nous())
        save_svg("card-myos.svg", build_card_myos())
        save_svg("card-algora.svg", build_card_algora())
        save_svg("card-vaultix.svg", build_card_vaultix())
        save_svg("card-mockforge.svg", build_card_mockforge())
        save_svg("pillars.svg", build_pillars())
        save_svg("stack.svg", build_stack(icons))
        save_svg("footer.svg", build_footer())
        save_svg("sec-work.svg", build_section_header("01", "FEATURED SYSTEMS & BUILDS", "CLICK ANY CARD TO EXPLORE", CYAN))
        save_svg("sec-focus.svg", build_section_header("02", "ENGINEERING FOCUS", "SYSTEMS · TOOLING · INTERACTIVE", AMBER))
        save_svg("sec-stack.svg", build_section_header("03", "TECH STACK MATRIX", "PRODUCTION & CORE TOOLS", VIOLET))
        save_svg("sec-telemetry.svg", build_section_header("04", "LIVE TELEMETRY & ACTIVITY", "AUTO-UPDATED DAILY VIA ACTIONS", EMERALD))

        # Action dock buttons
        save_svg(
            "btn-myos.svg",
            build_action_button(
                "Launch MyOs",
                "os-onyx.vercel.app",
                CYAN,
                '<rect x="2" y="3" width="20" height="14" rx="2.5" stroke="#38BDF8" stroke-width="1.8"/><line x1="8" y1="21" x2="16" y2="21" stroke="#38BDF8" stroke-width="1.8" stroke-linecap="round"/><line x1="12" y1="17" x2="12" y2="21" stroke="#38BDF8" stroke-width="1.8"/>',
            ),
        )
        save_svg(
            "btn-algora.svg",
            build_action_button(
                "Try Algora 3D",
                "algora-engine.vercel",
                EMERALD,
                '<rect x="3" y="13" width="4" height="8" rx="1" fill="#34D399"/><rect x="10" y="7" width="4" height="14" rx="1" fill="#34D399"/><rect x="17" y="3" width="4" height="18" rx="1" fill="#34D399"/>',
            ),
        )
        save_svg(
            "btn-source.svg",
            build_action_button(
                "Source Guide",
                "5 code deep-dives",
                AMBER,
                '<path d="M8 7L3 12l5 5M16 7l5 5-5 5M14 4l-4 16" stroke="#F59E0B" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
            ),
        )
        save_svg(
            "btn-linkedin.svg",
            build_action_button(
                "LinkedIn",
                "Connect with me",
                BLUE,
                '<rect x="3" y="3" width="18" height="18" rx="3" stroke="#60A5FA" stroke-width="1.8"/><circle cx="8" cy="8.5" r="1.2" fill="#60A5FA"/><line x1="8" y1="11.5" x2="8" y2="16.5" stroke="#60A5FA" stroke-width="1.8" stroke-linecap="round"/><path d="M12 16.5v-5m0 1.5c0-1.4 1.1-2 2.2-2s2.3.7 2.3 2.3v3.2" stroke="#60A5FA" stroke-width="1.8" stroke-linecap="round"/>',
            ),
        )
        save_svg(
            "btn-email.svg",
            build_action_button(
                "Email Me",
                "dhyanesh263@gmail",
                ROSE,
                '<rect x="2.5" y="4.5" width="19" height="15" rx="2.5" stroke="#FB7185" stroke-width="1.8"/><path d="M4 6.5l8 6.5 8-6.5" stroke="#FB7185" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
            ),
        )

    print(f"Generated studio assets in {OUT_DIR}")
    print(f"Stats: {stats['total_contribs']} contribs, {stats['total_commits']} commits, {stats['public_repos']} repos, streak {stats['longest_streak']}d")


if __name__ == "__main__":
    main()
