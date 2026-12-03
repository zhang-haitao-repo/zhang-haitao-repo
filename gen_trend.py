import json

with open("contrib.json", encoding="utf-8") as f:
    cal = json.load(f)

weeks = cal["weeks"]
weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
n = len(weekly)

W, H = 820, 230
pad_l, pad_r, pad_t, pad_b = 40, 20, 34, 30
plot_w = W - pad_l - pad_r
plot_h = H - pad_t - pad_b
max_v = max(weekly) or 1
max_v = max(max_v, 1)

bg, text, strong = "#0d1117", "#8b949e", "#c9d1d9"
purple, cyan = "#a78bfa", "#22d3ee"

def x_at(i):
    return pad_l + (plot_w * i / max(1, n - 1))

def y_at(v):
    return pad_t + plot_h - (plot_h * v / max_v)

pts = [(x_at(i), y_at(v)) for i, v in enumerate(weekly)]
line = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
area = line + f" L {pts[-1][0]:.1f},{pad_t+plot_h:.1f} L {pts[0][0]:.1f},{pad_t+plot_h:.1f} Z"
import math
length = sum(math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)) or 1

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution trend">',
    '<defs>',
    f'<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{purple}" stop-opacity="0.35"/><stop offset="100%" stop-color="{purple}" stop-opacity="0"/></linearGradient>',
    f'<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{cyan}"/><stop offset="100%" stop-color="{purple}"/></linearGradient>',
    '</defs>',
    f'<rect width="{W}" height="{H}" rx="8" fill="{bg}"/>',
    f'<text x="{pad_l}" y="20" font-family="sans-serif" font-size="13" font-weight="600" fill="{strong}">过去一年贡献趋势 · 共 {cal["totalContributions"]} 次</text>',
]

# 网格线
for k in range(5):
    y = pad_t + plot_h * k / 4
    label = int(max_v * (4 - k) / 4)
    svg.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{W-pad_r}" y2="{y:.1f}" stroke="#21262d" stroke-width="1"/>')
    svg.append(f'<text x="{pad_l-8}" y="{y+3:.1f}" font-family="sans-serif" font-size="9" fill="{text}" text-anchor="end">{label}</text>')

# 面积（淡入）
svg.append(f'<path d="{area}" fill="url(#fill)"><animate attributeName="opacity" from="0" to="1" dur="1.6s" fill="freeze"/></path>')
# 折线（绘制动画）
svg.append(
    f'<path d="{line}" fill="none" stroke="url(#ln)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" '
    f'stroke-dasharray="{length:.1f}" stroke-dashoffset="{length:.1f}">'
    f'<animate attributeName="stroke-dashoffset" from="{length:.1f}" to="0" dur="2.6s" fill="freeze"/></path>'
)
# 移动光点（沿折线）
svg.append(
    f'<circle r="4" fill="{cyan}"><animateMotion dur="2.6s" repeatCount="indefinite" path="{line}"/></circle>'
)
svg.append(f'<text x="{W-pad_r}" y="{H-8}" font-family="sans-serif" font-size="9" fill="{text}" text-anchor="end">每周贡献 · 自动生成，每日更新</text>')
svg.append("</svg>")

with open("assets/trend.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(svg))

print("WROTE assets/trend.svg", W, "x", H, "path length", int(length))
