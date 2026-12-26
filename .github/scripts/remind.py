"""開催まで14日以内で、プログラムが未掲載の発表会を1行ずつ出力する。"""
import datetime, json, pathlib, re

root = pathlib.Path(__file__).resolve().parents[2]
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()
for p in sorted((root / "_presentations").glob("*.md")):
    s = p.read_text(encoding="utf-8")
    d = re.search(r"(?m)^event_date: *(\d{4}-\d\d-\d\d)", s)
    t = re.search(r"(?m)^title: *(.+)$", s)
    if not d or not t or "<!-- program:start -->" in s or "## プログラム" in s:
        continue
    day = datetime.date.fromisoformat(d.group(1))
    if 0 <= (day - today).days <= 14:
        title = t.group(1).strip()
        title = json.loads(title) if title.startswith('"') else title
        print(f"{title}({day})")
