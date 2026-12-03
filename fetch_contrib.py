import json
import os
import subprocess
import urllib.request

# 优先使用 GitHub Actions 提供的 token，否则从本地 git credential helper 读取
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

query = (
    "query { user(login:\"zhang-haitao-repo\") { contributionsCollection { "
    "contributionCalendar { totalContributions weeks { contributionDays { "
    "date contributionCount } } } } } }"
)
payload = json.dumps({"query": query}).encode("utf-8")
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "User-Agent": "profile-builder",
    },
)
try:
    with urllib.request.urlopen(req, timeout=40) as resp:
        data = json.loads(resp.read().decode("utf-8"))
except Exception as e:
    print("REQUEST_FAILED:", repr(e))
    raise SystemExit(1)

if data.get("errors"):
    print("GQL_ERRORS:", json.dumps(data["errors"], ensure_ascii=False))
    raise SystemExit(1)

cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
counts = [
    d["contributionCount"]
    for w in cal["weeks"]
    for d in w["contributionDays"]
]
print("TOTAL:", cal["totalContributions"])
print("WEEKS:", len(cal["weeks"]))
print("ACTIVE_DAYS:", sum(1 for c in counts if c > 0))
print("MAX_DAY:", max(counts) if counts else 0)

# 保存完整日历数据供生成 SVG 使用
with open("contrib.json", "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False)
