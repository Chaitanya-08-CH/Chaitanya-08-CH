"""Draws the pictures of the profile page. The scan picture shows only what is in result.json."""

import base64
import json
from datetime import date
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
ASSETS = HERE.parent / "assets"
FONT = base64.b64encode((HERE / "mona-sans.woff2").read_bytes()).decode()

DEEP, FIELD, LINE = "#22050d", "#4b0c1e", "#6d2438"
INK, SOFT, CORAL = "#ffffff", "#ecccd3", "#ff7a66"

STYLE = f"""
@font-face{{font-family:"Mona Sans";src:url(data:font/woff2;base64,{FONT}) format("woff2");font-weight:400 700}}
text{{font-family:"Mona Sans",system-ui,-apple-system,"Segoe UI",sans-serif;fill:{INK}}}
.soft{{fill:{SOFT}}} .coral{{fill:{CORAL}}} .b{{font-weight:650}}
.dot{{fill:{SOFT};animation:lit 8s linear infinite both}}
.bar{{animation:sweep 8s linear infinite}}
.sea{{fill:#f0b9c2;animation:wave 6s ease-in-out infinite}}
@keyframes lit{{0%,6%{{fill:{CORAL};opacity:1}}16%,100%{{fill:{SOFT};opacity:.62}}}}
@keyframes wave{{0%,100%{{transform:translateY(-5px)}}50%{{transform:translateY(5px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.bar{{display:none}}}}
"""


def text(x: float, y: float, words: str, size: float, kind: str = "", end: bool = False) -> str:
    anchor = ' text-anchor="end"' if end else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{kind}"{anchor}>{escape(words)}</text>'


def picture(width: int, height: int, title: str, body: str, field: str = DEEP) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img"><title>{escape(title)}</title>'
        f"<style>{STYLE}</style>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" '
        f'fill="{field}" stroke="{LINE}"/>{body}</svg>\n'
    )


def sea(width: int, top: int, bottom: int) -> str:
    """Rows of dots that get closer and dimmer towards the horizon, and move like water."""
    dots, rows = [], 9
    for row in range(rows):
        near = (row + 1) / rows
        y = top + (bottom - top) * near**1.7
        gap = 14 + 20 * near
        count = int(width / gap) + 2
        for column in range(count):
            x = width / 2 + (column - (count - 1) / 2) * gap
            if not 8 < x < width - 8:
                continue
            delay = -((x / width) * 5 + row * 0.55) % 6
            dots.append(
                f'<circle class="sea" cx="{x:.0f}" cy="{y:.0f}" r="{0.7 + 1.3 * near:.1f}" '
                f'opacity="{0.2 + 0.6 * near:.2f}" style="animation-delay:-{delay:.1f}s"/>'
            )
    return "".join(dots)


def hero(narrow: bool) -> str:
    title = "Chaitanya Ch, IAM and cloud security engineer"
    if narrow:
        lines = ["I find the access", "nobody should still", "have, then automate", "it away."]
        body = sea(400, 268, 372) + text(28, 48, "Chaitanya Ch", 17, "b")
        body += text(28, 71, "IAM, cloud and AI security engineer", 15, "soft")
        body += "".join(text(28, 128 + 39 * i, line, 33, "b") for i, line in enumerate(lines))
        return picture(400, 390, title, body, FIELD)
    lines = ["I find the access nobody should", "still have, then automate it away."]
    body = sea(880, 182, 292) + text(44, 54, "Chaitanya Ch", 17, "b")
    body += text(836, 54, "IAM, cloud and AI security engineer", 15, "soft", end=True)
    body += "".join(text(44, 122 + 50 * i, line, 43, "b") for i, line in enumerate(lines))
    return picture(880, 310, title, body, FIELD)


def commits(x: float, y: float, width: float, count: int, row: int) -> str:
    """One dot for each commit that was read. The dots shrink when there are many."""
    gap = min(14.0, width / max(count, 1))
    radius = min(4.0, gap * 0.36)
    return "".join(
        f'<circle class="dot" cx="{x + gap * (i + 0.5):.1f}" cy="{y}" r="{radius:.1f}" '
        f'style="animation-delay:{8 * 0.84 * gap * i / width - 8:.2f}s"/>'
        for i in range(count)
    )


def dashboard(result: dict, narrow: bool) -> str:
    repos = result["repos"]
    total_commits = sum(repo["commits"] for repo in repos)
    total_packages = sum(repo["packages"] for repo in repos)
    when = date.fromisoformat(result["scanned_on"])
    scanned = f"Last clean scan: {when.day} {when:%B %Y}"
    title = (
        f"Security scan of {len(repos)} public repositories. {scanned}. "
        f"{result['secrets']} leaked secrets in {total_commits} commits, "
        f"{result['vulnerabilities']} known vulnerabilities in {total_packages} packages."
    )
    secrets, holes = str(result["secrets"]), str(result["vulnerabilities"])
    if narrow:
        left, top, right, step = 28, 292, 372, 66
        height = top + step * len(repos) + 74
        body = text(28, 50, "Security scan of my public code", 20, "b")
        body += text(28, 75, scanned, 14.5, "soft")
        for x, number, first, second in (
            (28, secrets, "leaked secrets", f"in {total_commits} commits"),
            (212, holes, "known vulnerabilities", f"in {total_packages:,} packages"),
        ):
            body += text(x - 4, 178, number, 104, "b")
            body += text(x, 208, first, 14.5, "b") + text(x, 229, second, 14.5, "soft")
        notes = ["Every commit and package is checked again", "each Monday by a GitHub Action."]
        body += "".join(text(28, height - 44 + 20 * i, n, 13.5, "soft") for i, n in enumerate(notes))
    else:
        left, top, right, step = 330, 128, 844, 62
        height = max(top + step * len(repos) + 62, 440)
        body = text(36, 54, "Security scan of my public code", 24, "b")
        body += text(844, 54, scanned, 15, "soft", end=True)
        for y, number, first, second in (
            (196, secrets, "leaked secrets", f"in {total_commits} commits"),
            (336, holes, "known vulnerabilities", f"in {total_packages:,} packages"),
        ):
            body += text(30, y, number, 120, "b")
            body += text(122, y - 42, first, 16, "b") + text(122, y - 19, second, 15, "soft")
        note = "Each dot is a commit. gitleaks and osv-scanner check them all again every Monday."
        body += text(36, height - 28, note, 14, "soft")
    for row, repo in enumerate(repos):
        y = top + step * row
        body += text(left, y, repo["name"], 15.5, "b")
        facts = f"{repo['packages']} packages"
        if repo["tests"] == "success" and not narrow:
            facts = f"tests pass, {facts}"
        body += text(right, y, facts, 14, "soft", end=True)
        body += commits(left, y + 20, right - left, repo["commits"], row)
        if row:
            body += f'<path d="M{left} {y - 24}H{right}" stroke="{LINE}"/>'
    bottom = top + step * len(repos) - 26
    # The bar needs its own keyframes, because its path depends on the layout.
    body += (
        f"<style>@keyframes sweep{{0%{{transform:none;opacity:1}}84%{{transform:translateX("
        f"{right - left}px);opacity:1}}90%,100%{{transform:translateX({right - left}px);opacity:0}}}}"
        f'</style><rect class="bar" x="{left}" y="{top - 18}" width="1.5" '
        f'height="{bottom - top + 18}" fill="{CORAL}"/>'
    )
    return picture(880 if not narrow else 400, height, title, body)


def bar(x: float, y: float, width: float, share: float, colour: str) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="14" rx="3" fill="{LINE}"/>'
        f'<rect x="{x}" y="{y}" width="{max(width * share, 3):.1f}" height="14" rx="3" fill="{colour}"/>'
    )


def squares(x: float, y: float, count: int, size: float, gap: float, colour: str) -> str:
    return "".join(
        f'<rect x="{x + i * (size + gap):.1f}" y="{y}" width="{size}" height="{size}" rx="2" fill="{colour}"/>'
        for i in range(count)
    )


def card(name: str, about: list[str], number: str, label: str, chart: str, tools: str) -> str:
    body = text(26, 42, name, 19, "b")
    body += "".join(text(26, 68 + 20 * i, line, 14.5, "soft") for i, line in enumerate(about))
    body += text(24, 158, number, 50, "b")
    body += chart + text(26, 186, label, 14.5, "b") + text(26, 218, tools, 13.5, "soft")
    return picture(416, 240, f"{name}. {' '.join(about)} {number} {label}. {tools}.", body)


def llm(narrow: bool) -> str:
    name = "LLM Security Testing Harness"
    title = (
        f"{name}. 48 attacks on an AI assistant, 5 tries each. With protections off 128 of 240 "
        "tries worked, with protections on 1 of 240."
    )
    if narrow:
        body = text(26, 42, name, 19, "b")
        body += text(26, 68, "48 attacks on an AI help desk assistant,", 14.5, "soft")
        body += text(26, 88, "5 tries each. How many worked?", 14.5, "soft")
        body += text(26, 124, "Protections off", 14.5) + text(390, 124, "128 of 240", 14.5, "b", True)
        body += bar(26, 132, 364, 128 / 240, CORAL)
        body += text(26, 174, "Protections on", 14.5) + text(390, 174, "1 of 240", 14.5, "b", True)
        body += bar(26, 182, 364, 1 / 240, INK)
        body += text(26, 222, "Python, Ollama, garak, OWASP Top 10 for LLMs", 13.5, "soft")
        return picture(416, 244, title, body)
    body = text(36, 50, name, 22, "b")
    for i, line in enumerate(["Can someone talk an AI assistant into leaking a", "password? 48 attacks, 5 tries each, on an", "assistant I built for a made-up company."]):
        body += text(36, 80 + 22 * i, line, 15, "soft")
    body += text(36, 172, "Python, Ollama, garak, OWASP Top 10 for LLMs", 13.5, "soft")
    body += text(440, 50, "Attacks that worked", 15, "soft")
    body += text(440, 84, "Protections off", 15) + text(844, 84, "128 of 240", 15, "b", True)
    body += bar(440, 93, 404, 128 / 240, CORAL)
    body += text(440, 144, "Protections on", 15) + text(844, 144, "1 of 240", 15, "b", True)
    body += bar(440, 153, 404, 1 / 240, INK)
    return picture(880, 200, title, body)


def cards() -> dict[str, str]:
    return {
        "iam-access-review-copilot": card(
            "IAM Access Review Copilot",
            ["Finds access people should no longer have,", "and asks each manager to keep or revoke it."],
            "384", "automated tests", access_lines(), "Python, FastAPI, PostgreSQL, Docker",
        ),
        "cloud-security-data-lake": card(
            "Cloud Security Data Lake",
            ["Turns raw AWS CloudTrail logs into findings", "mapped to MITRE ATT&CK."],
            "7 of 7", "planted attacks found in 8,518 records",
            squares(210, 134, 7, 20, 6, CORAL), "Python, DuckDB, SQL, Parquet",
        ),
        "claimsdesk": card(
            "ClaimsDesk",
            ["An insurance claims app whose payment limits", "hold when requests arrive together."],
            "321", "automated tests", ledger(), "C#, .NET 10, React, TypeScript, PostgreSQL",
        ),
        "claimsdesk-test-automation": card(
            "ClaimsDesk Test Automation",
            ["I planted bugs in copies of ClaimsDesk to", "check that this suite notices them."],
            "18 of 18", "planted bugs caught, plus 3 real ones",
            squares(248, 122, 9, 11, 5, CORAL) + squares(248, 138, 9, 11, 5, CORAL),
            "Playwright, TypeScript, axe, OpenAPI",
        ),
    }


def access_lines() -> str:
    """People on the left, apps on the right, and one line that should not be there."""
    left, right = [112, 128, 144, 160], [118, 137, 156]
    lines = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 2), (0, 2)]
    out = ""
    for a, b in lines:
        bad = (a, b) == (0, 2)
        out += f'<path d="M210 {left[a]}C290 {left[a]} 300 {right[b]} 384 {right[b]}" fill="none" stroke="{CORAL if bad else SOFT}" stroke-width="{2 if bad else 1}" opacity="{1 if bad else 0.55}"/>'
    out += "".join(f'<circle cx="210" cy="{y}" r="4" fill="{INK}"/>' for y in left)
    return out + "".join(f'<rect x="380" y="{y - 5}" width="10" height="10" rx="2" fill="{INK}"/>' for y in right)


def ledger() -> str:
    """Three payments that fit under the limit, and one that is refused."""
    out, x = "", 210.0
    for width in (66, 38, 46):
        out += f'<rect x="{x}" y="128" width="{width}" height="22" rx="2" fill="{SOFT}"/>'
        x += width + 3
    out += f'<rect x="{x + 6}" y="128" width="20" height="22" rx="2" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
    return out + f'<path d="M{x + 1} 118V160" stroke="{INK}" stroke-width="2"/>'


def main() -> None:
    result = json.loads((HERE / "result.json").read_text())
    ASSETS.mkdir(exist_ok=True)
    pictures = {f"card-{name}": svg for name, svg in cards().items()}
    for suffix, narrow in (("", False), ("-narrow", True)):
        pictures[f"hero{suffix}"] = hero(narrow)
        pictures[f"scan{suffix}"] = dashboard(result, narrow)
        pictures[f"card-llm-security-harness{suffix}"] = llm(narrow)
    for name, svg in pictures.items():
        (ASSETS / f"{name}.svg").write_text(svg)


if __name__ == "__main__":
    main()
