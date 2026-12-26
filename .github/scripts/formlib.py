"""Issue フォームの読み取りで、募集と開催通知に共通の部分。"""
import datetime, json, os, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parents[2]
issue = json.loads(pathlib.Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))["issue"]
errors = []

PRIVATE = re.compile(r"[@＠]|\[at\]|(?<![\d-])0\d{1,4}-\d{1,4}-\d{3,4}(?![\d-])|zoom\.us|パスコード|パスワード|ミーティング ?ID", re.I)

fields = {}
for block in re.split(r"(?m)^### ", (issue.get("body") or "").replace("\r", "")):
    label, _, value = block.partition("\n")
    value = value.strip()
    fields[label.strip()] = "" if value == "_No response_" else value


def raw(label, required=True):
    v = fields.get(label, "")
    if required and not v:
        errors.append(f"「{label}」が空です")
    if PRIVATE.search(v):
        errors.append(f"「{label}」にメールアドレス、電話番号、会議情報があるようです")
    return v


def text(label, required=True):
    return re.sub(r"[<>{}\[\]`]", "", " ".join(raw(label, required).split()))


def number():
    n = text("回数")
    if n and not re.fullmatch(r"[0-9]{1,3}", n):
        errors.append("「回数」は数字だけにしてください")
        return None
    return int(n) if n else None


def stop_if_errors():
    if errors:
        pathlib.Path(os.environ["MESSAGE_FILE"]).write_text(
            "下書きを作れませんでした。このIssueの本文を直して保存すると、もう一度作ります。\n\n"
            + "".join(f"- {e}\n" for e in errors), encoding="utf-8")
        sys.exit(1)


def setting(name):
    m = re.search(rf"(?m)^{name}: *\"?([^\"#\n]*)", (root / "_config.yml").read_text(encoding="utf-8"))
    return m.group(1).strip() if m else ""


def jp(d):
    return f"{d.year}年{d.month}月{d.day}日({'月火水木金土日'[d.weekday()]})"


def today():
    created = datetime.datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00"))
    return (created + datetime.timedelta(hours=9)).date()


def fill(template, values):
    body = (root / "templates" / template).read_text(encoding="utf-8")
    return re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), body)
