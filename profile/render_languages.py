#!/usr/bin/env python3
"""Render Most used languages card (segmented bar + list) from GitHub API.

Counts language bytes across the user's own public non-fork repositories,
same basis as github-readme-stats top-langs default (size_weight=1).
"""
import json
import os
import sys
import urllib.request

USER = "OWWZO"
OUT = os.path.join(os.path.dirname(__file__), "..", "images", "profile")
COLORS = {
    "TypeScript": "#3178c6", "Java": "#b07219", "JavaScript": "#e8c832",
    "Kotlin": "#A97BFF", "Python": "#3572A5", "C++": "#f34b7d",
    "HTML": "#e34c26", "CSS": "#663399", "Vue": "#41b883", "Go": "#00ADD8",
    "Rust": "#dea584", "Shell": "#89e051", "C": "#555555",
}

def fetch_bytes():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-languages"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    def get(url):
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    totals = {}
    page = 1
    while True:
        repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner")
        if not repos:
            break
        for repo in repos:
            if repo.get("fork"):
                continue
            for lang, size in get(repo["languages_url"]).items():
                totals[lang] = totals.get(lang, 0) + size
        page += 1
    return totals

def render(totals, dark=False):
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:5]
    total = sum(v for _, v in top) or 1
    if dark:
        bg, ink, sub = "#1E3A5F", "#EAF2FC", "#AEC4DE"
    else:
        bg, ink, sub = "#E1EDFA", "#16283F", "#546E8C"
    W, H, x0, bw = 495, 240, 25, 445
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<style>.sans{font-family:-apple-system,"Segoe UI","Noto Sans SC",sans-serif}</style>',
        f'<rect width="{W}" height="{H}" rx="10" fill="{bg}"/>',
        f'<text x="{x0}" y="38" class="sans" font-size="20" font-weight="700" fill="{ink}">Most used languages</text>',
        f'<clipPath id="bar"><rect x="{x0}" y="54" width="{bw}" height="10" rx="5"/></clipPath>',
        '<g clip-path="url(#bar)">',
    ]
    x = x0
    for lang, size in top:
        w = bw * size / total
        parts.append(f'<rect x="{x:.1f}" y="54" width="{w:.1f}" height="10" fill="{COLORS.get(lang, "#8b949e")}"/>')
        x += w
    parts.append("</g>")
    y = 102
    for lang, size in top:
        pct = size / total * 100
        parts.append(f'<circle cx="{x0 + 5}" cy="{y - 5}" r="5" fill="{COLORS.get(lang, "#8b949e")}"/>')
        parts.append(f'<text x="{x0 + 20}" y="{y}" class="sans" font-size="15" fill="{sub}">{lang}</text>')
        parts.append(f'<text x="{x0 + bw}" y="{y}" text-anchor="end" class="sans" font-size="15" font-weight="700" fill="{ink}">{pct:.2f}%</text>')
        y += 29
    parts.append("</svg>")
    return "\n".join(parts) + "\n"

def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--from-json":
        totals = json.load(open(sys.argv[2]))
    else:
        totals = fetch_bytes()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "languages-v2-light.svg"), "w").write(render(totals, False))
    open(os.path.join(OUT, "languages-v2-dark.svg"), "w").write(render(totals, True))
    print(sorted(totals.items(), key=lambda kv: -kv[1])[:5])

if __name__ == "__main__":
    main()
