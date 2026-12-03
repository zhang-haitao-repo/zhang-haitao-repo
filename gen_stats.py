import json
import os
import subprocess
import urllib.request

# 读取 token
token = os.environ.get("GITHUB_TOKEN")
if not token:
    p = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
    )
    for line in p.stdout.splitlines():
        if line.startswith("password="):
            token = line.split("=", 1)[1]
            break
if not token:
    print("NO_TOKEN")
    raise SystemExit(1)

query = """
query {
  user(login: "zhang-haitao-repo") {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER) {
      nodes {
        stargazerCount
        isFork
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""
payload = json.dumps({"query": query}).encode()
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "User-Agent": "profile-builder",
    },
)
with urllib.request.urlopen(req, timeout=40) as resp:
    data = json.loads(resp.read().decode())
if data.get("errors"):
    print("GQL_ERRORS:", json.dumps(data["errors"], ensure_ascii=False))
    raise SystemExit(1)

user = data["data"]["user"]
followers = user["followers"]["totalCount"]
repos = [r for r in user["repositories"]["nodes"] if not r["isFork"]]
total_stars = sum(r["stargazerCount"] for r in repos)
repo_count = len(repos)

# 读取贡献总数（若 contrib.json 存在）
total_contrib = 0
try:
    with open("contrib.json", encoding="utf-8") as f:
        total_contrib = json.load(f)["totalContributions"]
except Exception:
    pass

bg, text, strong = "#0d1117", "#8b949e", "#c9d1d9"
purple, cyan = "#a78bfa", "#22d3ee"

# ---------- stats.svg ----------
sw, sh = 460, 150
items = [
    ("Followers", followers, purple),
    ("Stars", total_stars, cyan),
    ("Repositories", repo_count, "#34d399"),
    ("Contributions", total_contrib, "#fbbf24"),
]
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" role="img" aria-label="GitHub stats">',
    f'<rect width="{sw}" height="{sh}" rx="8" fill="{bg}"/>',
    f'<text x="20" y="28" font-family="sans-serif" font-size="14" font-weight="600" fill="{strong}">GitHub 数据概览</text>',
    f'<line x1="20" y1="38" x2="{sw-20}" y2="38" stroke="#21262d"/>',
]
for i, (label, value, color) in enumerate(items):
    x = 20 + i * 110
    svg.append(f'<text x="{x}" y="76" font-family="sans-serif" font-size="24" font-weight="700" fill="{color}">{value}</text>')
    svg.append(f'<text x="{x}" y="98" font-family="sans-serif" font-size="11" fill="{text}">{label}</text>')
svg.append(f'<text x="20" y="132" font-family="sans-serif" font-size="10" fill="{text}">@zhang-haitao-repo · 自动生成，每日更新</text>')
svg.append("</svg>")
with open("assets/stats.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg))

# ---------- languages.svg ----------
lang_sizes = {}
lang_colors = {}
for r in repos:
    for e in r["languages"]["edges"]:
        n = e["node"]["name"]
        lang_sizes[n] = lang_sizes.get(n, 0) + e["size"]
        lang_colors[n] = e["node"]["color"] or "#8b949e"

total_size = sum(lang_sizes.values()) or 1
top = sorted(lang_sizes.items(), key=lambda kv: -kv[1])[:6]
lw, lh = 460, 40 + len(top) * 26 + 20
svg2 = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw}" height="{lh}" viewBox="0 0 {lw} {lh}" role="img" aria-label="Top languages">',
    f'<rect width="{lw}" height="{lh}" rx="8" fill="{bg}"/>',
    f'<text x="20" y="26" font-family="sans-serif" font-size="14" font-weight="600" fill="{strong}">主要语言</text>',
]
for i, (name, size) in enumerate(top):
    pct = size / total_size * 100
    y = 44 + i * 26
    color = lang_colors.get(name, "#8b949e")
    svg2.append(f'<text x="20" y="{y+10}" font-family="sans-serif" font-size="11" fill="{strong}">{name}</text>')
    svg2.append(f'<rect x="100" y="{y}" width="300" height="12" rx="6" fill="#21262d"/>')
    svg2.append(f'<rect x="100" y="{y}" width="{max(2, 300*pct/100):.1f}" height="12" rx="6" fill="{color}"/>')
    svg2.append(f'<text x="410" y="{y+10}" font-family="sans-serif" font-size="10" fill="{text}">{pct:.1f}%</text>')
svg2.append("</svg>")
with open("assets/languages.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg2))

print("WROTE assets/stats.svg, assets/languages.svg")
print("followers:", followers, "stars:", total_stars, "repos:", repo_count, "contrib:", total_contrib)
print("langs:", ", ".join(f"{n} {s/total_size*100:.0f}%" for n, s in top))
