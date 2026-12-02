import json, os, urllib.request
from collections import Counter
from html import escape

USER = os.environ.get("GH_USER", "KelashHeerani")
TOKEN = os.environ.get("GH_TOKEN")
HIDE = set()          # e.g. {"Jupyter Notebook", "CSS"}
COLORS = ["#A78BFA", "#22D3EE", "#10B981", "#F59E0B", "#F472B6", "#60A5FA"]

def api(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

def fetch():
    total, page = Counter(), 1
    while True:
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
        if not repos:
            return total
        for repo in repos:
            if not repo["fork"]:          # forks are not your code
                total.update(api(repo["languages_url"]))
        page += 1

def render(total):
    data = [(n, b) for n, b in total.most_common() if n not in HIDE]
    whole = sum(b for _, b in data)
    if not whole:
        raise SystemExit("No language data found")
    top = data[:6]
    height = 130 + 38 * len(top)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" font-family="monospace" font-size="14">',
           f'<rect x="1" y="1" width="898" height="{height-2}" rx="12" fill="#0A101F" stroke="#22D3EE" stroke-opacity=".5"/>']
    for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
        out.append(f'<circle cx="{24+i*20}" cy="22" r="6" fill="{c}"/>')
    out.append('<text x="450" y="27" fill="#64748B" text-anchor="middle">languages.sh --top</text>')
    out.append('<text x="28" y="66" fill="#22D3EE">CODE.SPECTRUM</text>')
    x = 28.0
    shown = sum(b for _, b in top)
    for (name, size), color in zip(top, COLORS):     # one stacked bar
        w = 844 * size / shown
        out.append(f'<rect x="{x:.1f}" y="78" width="{w:.1f}" height="10" fill="{color}"/>')
        x += w
    for row, ((name, size), color) in enumerate(zip(top, COLORS)):
        y, share = 124 + row * 38, size / whole
        lit = max(1, round(share * 40))
        out.append(f'<text x="28" y="{y}" fill="#E2E8F0">{escape(name[:18])}</text>')
        for i in range(40):                           # 1 block = 2.5%
            bx = 200 + i * 15
            out.append(f'<rect x="{bx}" y="{y-12}" width="11" height="15" rx="2" fill="#1E293B"/>')
            if i < lit:
                start = row * 0.15 + i * 0.04
                out.append(f'<rect x="{bx}" y="{y-12}" width="11" height="15" rx="2" fill="{color}">'
                           f'<animate attributeName="opacity" values="1;.35;1" dur="2.4s" begin="{start:.2f}s" repeatCount="indefinite"/></rect>')
        out.append(f'<text x="872" y="{y}" fill="{color}" text-anchor="end">{share*100:.1f}%</text>')
    out.append("</svg>")
    return "".join(out)

if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    with open("dist/languages.svg", "w") as f:
        f.write(render(fetch()))
