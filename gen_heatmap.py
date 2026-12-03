import json
from datetime import date, datetime

with open("contrib.json", encoding="utf-8") as f:
    cal = json.load(f)

weeks = cal["weeks"]
cell, gap = 11, 3
step = cell + gap
left, top = 34, 30
width = left + len(weeks) * step + 12
height = top + 7 * step + 46

# 主题色，与主页横幅统一（深色背景 + 紫青渐变）
bg = "#0d1117"
empty = "#1c2128"
levels = ["#164e63", "#0e7490", "#0891b2", "#22d3ee", "#a78bfa"]
text = "#8b949e"
strong = "#c9d1d9"

parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Contribution heatmap">',
    f'<rect width="{width}" height="{height}" rx="8" fill="{bg}"/>',
    f'<text x="{left}" y="18" font-family="sans-serif" font-size="12" fill="{strong}" font-weight="600">贡献热力图 · 过去一年 {cal["totalContributions"]} 次贡献</text>',
]

# 月份标签
month_names = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]
last_month = None
for w in weeks:
    d = datetime.strptime(w["contributionDays"][0]["date"], "%Y-%m-%d").date()
    if d.month != last_month:
        x = left + weeks.index(w) * step
        parts.append(
            f'<text x="{x}" y="{top - 8}" font-family="sans-serif" font-size="10" fill="{text}">{month_names[d.month - 1]}</text>'
        )
        last_month = d.month

# 星期标签
for i, label in enumerate(["一", "", "三", "", "五", "", "日"]):
    if label:
        y = top + i * step + cell - 1
        parts.append(
            f'<text x="6" y="{y}" font-family="sans-serif" font-size="9" fill="{text}">{label}</text>'
        )

# 贡献格子
for wi, w in enumerate(weeks):
    for di, day in enumerate(w["contributionDays"]):
        c = day["contributionCount"]
        idx = 0 if c == 0 else min(1 + (c - 1) // 2, 4)
        fill = empty if c == 0 else levels[idx]
        x = left + wi * step
        y = top + di * step
        parts.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}"><title>{day["date"]}: {c} 次贡献</title></rect>'
        )

# 图例
legend_y = top + 7 * step + 14
parts.append(
    f'<text x="{left}" y="{legend_y + 9}" font-family="sans-serif" font-size="10" fill="{text}">少</text>'
)
for i, fill in enumerate([empty] + levels):
    x = left + 22 + i * (cell + 3)
    parts.append(f'<rect x="{x}" y="{legend_y}" width="{cell}" height="{cell}" rx="2" fill="{fill}"/>')
parts.append(
    f'<text x="{left + 22 + 6 * (cell + 3) + 4}" y="{legend_y + 9}" font-family="sans-serif" font-size="10" fill="{text}">多</text>'
)

parts.append("</svg>")

with open("assets/contributions.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(parts))

print("WROTE assets/contributions.svg", width, "x", height)
