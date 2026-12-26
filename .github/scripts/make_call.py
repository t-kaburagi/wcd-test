"""Issue フォームの内容から、発表会ページと募集のお知らせを作る。"""
import datetime, json, re

from formlib import errors, fill, jp, root, setting, stop_if_errors, text, today

def date(label, required=True):
    v = text(label, required)
    if not v:
        return None
    try:
        return datetime.date.fromisoformat(v)
    except ValueError:
        errors.append(f"「{label}」は 2027-03-10 の形で書いてください(入力: {v})")

number = text("回数")
if number and not re.fullmatch(r"[0-9]{1,3}", number):
    errors.append("「回数」は数字だけにしてください")
day, end = date("開催日"), date("終了日", False)
deadline, manuscript = date("発表申込締切"), date("原稿締切")
place, address, style = text("会場"), text("住所", False), text("開催形式")
theme = text("テーマ・ひとこと", False)
if day and deadline and manuscript and not deadline <= manuscript < day:
    errors.append("日付の順番を確認してください(申込締切 → 原稿締切 → 開催日)")
if day and end and end < day:
    errors.append("「終了日」が開催日より前です")

page = root / "_presentations" / f"{int(number):03d}.md" if number.isdigit() else None
if page and page.exists():
    errors.append(f"第{number}回のページはすでにあります。直すときはファイルを編集してください")

stop_if_errors()

test = "【テスト】" if setting("test_mode") == "true" else ""
title = f"{test}第{int(number)}回 研究発表会"

q = lambda s: json.dumps(s, ensure_ascii=False)
front = [f"title: {q(title)}", f"event_date: {day}"]
if end and end != day:
    front.append(f"end_date: {end}")
front += [f"deadline: {deadline}", f"place: {q(f'{place}({style})')}"]
if address:
    front.append(f"address: {q(address)}")
page.parent.mkdir(exist_ok=True)
page.write_text("---\n" + "\n".join(front) + "\n---\n" + (theme + "\n\n" if theme else "")
                + "プログラムは決まりしだい掲載します。\n", encoding="utf-8", newline="\n")

values = {
    "title": title, "theme": theme, "place": place, "style": style,
    "year_date": jp(day) + (f"〜{jp(end)}" if end and end != day else ""),
    "deadline": jp(deadline), "manuscript": jp(manuscript),
    "page_link": "{{ '/presentations/%03d/' | relative_url }}" % int(number),
}
post = root / "_posts" / f"{today()}-boshu-{int(number)}.md"
post.write_text(f"---\ntitle: {q(title + ' 発表募集のお知らせ')}\ncategory_label: 発表会\n---\n" + fill("募集文.md", values),
                encoding="utf-8", newline="\n")
