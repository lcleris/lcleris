"""Rebuild assets/banner.svg with live GitHub contributions.

Usage: GITHUB_TOKEN=... python3 scripts/banner.py [login]
"""
import json
import os
import sys
import urllib.request

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "lcleris"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "banner.svg")
WEEKS = 26

QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionLevel } }
      }
    }
  }
}"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
PALETTE = ["#1b2636", "#23405a", "#2f6a8f", "#c8632a", "#d4784a"]
MONO = "'SF Mono','Fira Code',monospace"
SANS = "'SF Pro Display','Segoe UI',system-ui,sans-serif"
TECH = ["React", "React Native", "TypeScript", "Expo", "Hono", "oRPC", "Rust", "XState", "TanStack",
        "Tailwind", "Go", "Kubernetes", "Docker", "Turborepo", "Claude Code", "MCP"]
W, H = 860, 250


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[LEVELS[d["contributionLevel"]] for d in w["contributionDays"]] for w in cal["weeks"]]
    return cal["totalContributions"], weeks[-WEEKS:]


def odometer(x, y, value, size, fill, delay):
    """Each digit is a 0-9 column that rolls up to its value once on load."""
    lh, cx, out = size * 1.15, x, []
    for k, ch in enumerate(value):
        if not ch.isdigit():
            out.append(f'<text x="{cx:g}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="800" fill="{fill}">{ch}</text>')
            cx += size * (0.3 if ch in ",." else 0.55)
            continue
        cid = f"d{x}_{k}"
        out.append(f'<clipPath id="{cid}"><rect x="{cx:g}" y="{y - size * 0.95:g}" width="{size * 0.66:g}" height="{lh:g}"/></clipPath>')
        col = "".join(f'<text x="{cx:g}" y="{y + i * lh:g}" font-family="{SANS}" font-size="{size}" font-weight="800" fill="{fill}">{i % 10}</text>' for i in range(20))
        out.append(f'<g clip-path="url(#{cid})"><g class="roll" style="--to:{-(10 + int(ch)) * lh:g}px;animation-delay:{delay + k * 0.12:.2f}s">{col}</g></g>')
        cx += size * 0.62
    return "\n".join(out)


def render(total, weeks):
    stats = [("10+", "years shipping", "#e8e4d8"), ("6", "companies", "#e8e4d8"),
             (f"{total:,}", "contributions · last year", "#d4784a")]
    parts = []
    for i, (value, label, fill) in enumerate(stats):
        x = 40 + i * 150
        parts.append(odometer(x, 168, value, 30, fill, 0.2 + i * 0.25))
        parts.append(f'<text x="{x}" y="188" font-family="{MONO}" font-size="10" letter-spacing="1" fill="#5a8aaa">{label}</text>')

    hx, hy = W - 40 - WEEKS * 13, 42
    for c, week in enumerate(weeks):
        for r, level in enumerate(week):
            parts.append(f'<rect class="cell" x="{hx + c * 13}" y="{hy + r * 13}" width="10" height="10" rx="2" fill="{PALETTE[level]}" style="animation-delay:{c * 0.03 + r * 0.01:.2f}s"/>')
    parts.append(f'<text x="{hx}" y="{hy + 7 * 13 + 16}" font-family="{MONO}" font-size="10" fill="#4a7a9b">contributions · last 6 months</text>')

    items, x = [], 0
    for t in TECH:
        items.append(f'<text x="{x:g}" y="0">{t}</text><text x="{x + len(t) * 7.2 + 14:g}" y="0" fill="#d4784a">◆</text>')
        x += len(t) * 7.2 + 36
    span, marquee = x, "".join(items)

    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<style>
.roll{{animation:roll 1.6s cubic-bezier(.16,1,.3,1) both}}
@keyframes roll{{from{{transform:translateY(0)}}to{{transform:translateY(var(--to))}}}}
.cell{{animation:pop .5s ease-out both}}
@keyframes pop{{from{{opacity:0}}to{{opacity:1}}}}
.mq{{animation:mq 40s linear infinite}}
@keyframes mq{{from{{transform:translateX(0)}}to{{transform:translateX(-{span:g}px)}}}}
@media (prefers-reduced-motion:reduce){{.mq,.cell{{animation:none}}.roll{{animation-duration:0s}}}}
</style>
<defs>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#2a3f58"/></pattern>
<radialGradient id="glow" cx="80%" cy="30%" r="50%"><stop offset="0" stop-color="#d4784a" stop-opacity=".16"/><stop offset="1" stop-color="#d4784a" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#141c29"/><stop offset=".08" stop-color="#141c29" stop-opacity="0"/><stop offset=".92" stop-color="#141c29" stop-opacity="0"/><stop offset="1" stop-color="#141c29"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#141c29"/><rect width="{W}" height="{H}" fill="url(#dots)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>
<text x="40" y="44" font-family="{MONO}" font-size="11" letter-spacing="3" fill="#4a7a9b">// SOFTWARE ENGINEER <tspan fill="#1d9e75">● </tspan><tspan fill="#5a8aaa">@ Vertuoza</tspan></text>
<text x="40" y="92" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="-1" fill="#e8e4d8">Loan <tspan fill="#d4784a">CLERIS</tspan></text>
<text x="40" y="118" font-family="{MONO}" font-size="12" fill="#8ab4cc">Belgium · React Native · Rust · Agentic coding</text>
{chr(10).join(parts)}
<line x1="0" y1="208" x2="{W}" y2="208" stroke="#22324a"/>
<g font-family="{MONO}" font-size="12" fill="#8ab4cc"><g transform="translate(20,234)"><g class="mq">{marquee}<g transform="translate({span:g},0)">{marquee}</g></g></g></g>
<rect y="209" width="{W}" height="41" fill="url(#fade)"/>
</g>
</svg>
'''


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is required")
    total, weeks = fetch(LOGIN, token)
    assert len(weeks) == WEEKS and total >= 0, (total, len(weeks))
    with open(OUT, "w") as f:
        f.write(render(total, weeks))
    print(f"banner.svg: {total} contributions")
