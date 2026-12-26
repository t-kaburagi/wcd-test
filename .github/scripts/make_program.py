"""Issue フォームの内容から、当日プログラムの掲載・お知らせ・メール文面を作る。"""
import datetime, html, json, os, pathlib, re

from formlib import errors, fill, jp, number, raw, root, setting, stop_if_errors, text, today

n = number()
program = raw("プログラム").strip()
link = text("参加申込・開催案内のURL", False)
note = text("ひとこと", False)
if link and not re.fullmatch(r"https://[A-Za-z0-9./?=&_%#~:+-]+", link):
    errors.append("URLは https:// で始まる1つだけにしてください")
page = root / "_presentations" / f"{n:03d}.md" if n is not None else None
if page and not page.exists():
    errors.append(f"第{n}回の開催ページがありません。先に「発表募集を作る」で公開してください")
stop_if_errors()

source = page.read_text(encoding="utf-8")
_, front, body = source.split("---\n", 2)


def value(key):
    m = re.search(rf"(?m)^{key}: (.+)$", front)
    if not m:
        return None
    v = m.group(1).strip()
    return json.loads(v) if v.startswith('"') else v


day = datetime.date.fromisoformat(value("event_date"))
end = value("end_date")
year_date = jp(day) + (f"〜{jp(datetime.date.fromisoformat(end))}" if end else "")
title, place = value("title"), value("place") or ""


def esc(s):
    return html.escape(s).replace("{", "&#123;").replace("}", "&#125;")


blocks = ["<p>" + "<br>\n".join(esc(l.strip()) for l in b.split("\n")) + "</p>"
          for b in re.split(r"\n\s*\n", program) if b.strip()]
if link:
    blocks.append(f'<p><a href="{esc(link)}">参加申込・開催案内</a></p>')
section = "<!-- program:start -->\n<h2>プログラム</h2>\n" + "\n".join(blocks) + "\n<!-- program:end -->"
if "<!-- program:start -->" in body:
    body = re.sub(r"(?s)<!-- program:start -->.*?<!-- program:end -->", lambda m: section, body)
else:
    body = body.replace("プログラムは決まりしだい掲載します。", "").rstrip() + "\n\n" + section + "\n"
page.write_text("---\n" + front + "---\n" + body, encoding="utf-8", newline="\n")

old = sorted((root / "_posts").glob(f"*-program-{n}.md"))
post = old[0] if old else root / "_posts" / f"{today()}-program-{n}.md"
q = lambda s: json.dumps(s, ensure_ascii=False)
values = {"title": title, "year_date": year_date, "place": place, "note": note,
          "page_link": "{{ '/presentations/%03d/' | relative_url }}" % n}
post.write_text(f"---\ntitle: {q(title + ' プログラムのお知らせ')}\ncategory_label: 発表会\n---\n" + fill("開催通知.md", values),
                encoding="utf-8", newline="\n")

owner, repo = os.environ.get("GITHUB_REPOSITORY", "owner/repo").split("/")
base = (setting("url") or f"https://{owner}.github.io") + setting("baseurl")
values.update(program=program, page_url=f"{base}/presentations/{n:03d}/")
mail = fill("開催通知メール.txt", values).replace("```", "")
pathlib.Path(os.environ["MESSAGE_FILE"] + ".extra").write_text(
    "\n### メール文面(公開を確認してから、メーリングリストに送ってください)\n\n```text\n" + mail + "\n```\n",
    encoding="utf-8")
