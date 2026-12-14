"""실행 중인 사이트에서 '유지할 기능'(notes/request.md)이 보이는 그대로를 기록한다.

    python baseline/capture_http.py http://127.0.0.1:8040 baseline/<판>

HTML 마크업 전체가 아니라 기능의 '의미'(메뉴 링크, 글 순서, 원산지, 영업시간 …)를 뽑아
JSON으로 남긴다. 그래야 업그레이드 뒤 마크업이 조금 바뀌어도 기능이 같은지 비교할 수 있다.
문의 양식은 실제로 POST하므로 FormSubmission 한 건이 DB에 쌓인다.
"""
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup

BASE = sys.argv[1].rstrip("/")
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def fetch(path, data=None, headers=None):
    req = urllib.request.Request(BASE + path, data=data, headers=headers or {})
    try:
        with opener.open(req) as r:
            return r.status, r.geturl().replace(BASE, ""), r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, path, e.read().decode("utf-8", "replace")


def soup(path):
    status, final, html = fetch(path)
    assert status == 200, (path, status)
    return final, BeautifulSoup(html, "html.parser")


def text(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)) if el else None


def local(href):
    """사이트 안 링크면 경로만, 밖이면 None."""
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return None
    u = urllib.parse.urlparse(urllib.parse.urljoin(BASE + "/", href))
    if u.netloc != urllib.parse.urlparse(BASE).netloc:
        return None
    return u.path + (("?" + u.query) if u.query else "")


def save(name, obj):
    (OUT / f"{name}.json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )
    print("saved", name)


# ---------------------------------------------------------------- 메뉴
def menu_of(s):
    nav = s.find(id="main-navigation")
    items = []
    if nav:
        for li in nav.select("ul.nav > li"):
            a = li.find("a")
            items.append({
                "title": text(a),
                "href": local(a.get("href")),
                "active": "active" in (li.get("class") or []),
                "children": [
                    {"title": text(c), "href": local(c.get("href"))}
                    for c in li.select("ul.dropdown-menu a")
                ],
            })
    btn = s.select_one(".navbar-toggle")
    return {
        "logo_href": local(s.select_one("a.logo").get("href")) if s.select_one("a.logo") else None,
        "items": items,
        "toggle_button": None if not btn else {
            "data_toggle": btn.get("data-toggle"),
            "data_target": btn.get("data-target"),
            "aria_label": btn.get("aria-label"),
            "target_exists": bool(btn.get("data-target") and s.select_one(btn.get("data-target"))),
            "target_classes": (s.select_one(btn.get("data-target")).get("class")
                               if btn.get("data-target") and s.select_one(btn.get("data-target")) else None),
        },
        "scripts": [local(x.get("src")) for x in s.find_all("script", src=True)],
    }


def crawl():
    """홈에서 사이트 안 링크만 따라가 닿는 모든 화면과, 각 화면의 메뉴를 기록한다."""
    seen, order, menus = set(), [], {}
    queue = ["/"]
    while queue:
        path = queue.pop(0)
        if path in seen:
            continue
        seen.add(path)
        status, final, html = fetch(path)
        ctype_html = html.lstrip().lower().startswith("<!doctype html")
        order.append({"path": path, "status": status, "final": final})
        if status != 200 or not ctype_html:
            continue
        s = BeautifulSoup(html, "html.parser")
        menus[path] = menu_of(s)
        for a in s.find_all("a", href=True):
            p = local(a["href"])
            if p and not p.startswith(("/static/", "/media/", "/admin", "/django-admin",
                                       "/__debug__", "/documents/", "/api/")) and p not in seen:
                queue.append(p)
    return order, menus


# ---------------------------------------------------------------- 블로그
def blog():
    _, s = soup("/blog/")
    def posts(sp):
        return [{"title": text(li.select_one(".blog-list-title")),
                 "href": local(li.find("a").get("href"))}
                for li in sp.select(".blog-list .blog-list-item")]
    index = {"posts": dedupe(posts(s)),
             "tag_links": sorted({local(a["href"]) for a in s.find_all("a", href=True)
                                  if local(a["href"]) and "/blog/tags/" in local(a["href"])})}
    by_tag = {}
    for href in index["tag_links"]:
        _, ts = soup(href)
        by_tag[href] = {"heading": text(ts.select_one(".outline")),
                        "posts": dedupe(posts(ts))}
    post_tags = {}
    for p in index["posts"]:
        _, ps = soup(p["href"])
        post_tags[p["href"]] = sorted({local(a["href"]) for a in ps.find_all("a", href=True)
                                       if local(a["href"]) and "/blog/tags/" in local(a["href"])})
    status, final, _ = fetch("/blog/tags/no-such-tag/")
    return {"index": index, "by_tag": by_tag, "post_tags": post_tags,
            "unknown_tag": {"status": status, "final": final}}


def dedupe(items):
    out, seen = [], set()
    for i in items:
        if i["href"] not in seen:
            seen.add(i["href"])
            out.append(i)
    return out


# ---------------------------------------------------------------- 빵
def labelled(s, label):
    for h in s.find_all("h4"):
        if text(h) == label:
            p = h.find_next_sibling("p")
            return text(p)
    return None


def breads():
    _, s = soup("/breads/")
    links = dedupe([{"title": None, "href": local(a["href"])} for a in s.find_all("a", href=True)
                    if local(a["href"]) and re.fullmatch(r"/breads/[^/]+/", local(a["href"]))])
    out = {}
    for l in links:
        _, bs = soup(l["href"])
        out[l["href"]] = {"title": text(bs.select_one("h1")),
                          "origin": labelled(bs, "Origin"), "type": labelled(bs, "Type")}
    return {"index_links": [l["href"] for l in links], "pages": out}


# ---------------------------------------------------------------- 매장
def locations():
    _, s = soup("/locations/")
    links = dedupe([{"href": local(a["href"])} for a in s.find_all("a", href=True)
                    if local(a["href"]) and re.fullmatch(r"/locations/[^/]+/", local(a["href"]))])
    out = {}
    for l in links:
        _, ls = soup(l["href"])
        status_text = None
        for cand in ("This location is currently open", "Sorry, this location is currently closed"):
            if cand in ls.get_text(" "):
                status_text = cand
        out[l["href"]] = {
            "title": text(ls.select_one("h1")),
            "hours": [{"datetime": t.get("datetime"), "day": text(t.select_one(".day")),
                       "hours": text(t.select_one(".hours"))}
                      for t in ls.select("time.location-time")],
            "status_text": status_text,
        }
    return {"captured_at_server_local": datetime.now().isoformat(timespec="seconds"),
            "index_links": [l["href"] for l in links], "pages": out}


# ---------------------------------------------------------------- 검색
QUERIES = ["bread", "yeast", "baking", "london", "york", "anpan", "iceland", "soda",
           "france", "sourdough", "zzzz-no-match"]


def search():
    out = {}
    for q in QUERIES:
        pages, n = [], 1
        while True:
            _, s = soup("/search/?" + urllib.parse.urlencode({"q": q, "page": n}))
            col = s.select_one(".col-md-8")
            got = [{"kind": text(h).replace(text(h.find("a")), "").strip(),
                    "title": text(h.find("a")), "href": local(h.find("a").get("href"))}
                   for h in col.select("ul > li > h4") if h.find("a")]
            if n == 1:
                summary = text(col).replace("Search results", "", 1).strip() if not got else None
            pages.extend(got)
            nxt = s.find("a", href=re.compile(r"page=%d" % (n + 1)))
            if not nxt or n > 10:
                break
            n += 1
        out[q] = {"results": dedupe(pages), "empty_text": summary}
    return out


# ---------------------------------------------------------------- 문의
def contact():
    _, s = soup("/contact-us/")
    form = s.find("form", attrs={"method": re.compile("post", re.I)})
    fields = []
    data = {}
    for el in form.find_all(["input", "textarea", "select"]):
        name, typ = el.get("name"), (el.get("type") or el.name)
        if not name:
            continue
        if name == "csrfmiddlewaretoken":
            data[name] = el.get("value")
            continue
        fields.append({"name": name, "type": typ,
                       "label": text(s.find("label", attrs={"for": el.get("id")}))})
        if typ == "email":
            data[name] = "baseline@example.com"
        elif typ in ("number",):
            data[name] = "1"
        elif el.name == "select":
            opt = el.find("option", value=True)
            data[name] = opt["value"] if opt else ""
        elif typ in ("checkbox", "radio"):
            data[name] = el.get("value", "on")
        else:
            data[name] = "baseline capture"
    status, final, html = fetch(
        "/contact-us/", data=urllib.parse.urlencode(data).encode(),
        headers={"Referer": BASE + "/contact-us/",
                 "Content-Type": "application/x-www-form-urlencoded"})
    rs = BeautifulSoup(html, "html.parser")
    body = rs.select_one(".container .col-md-8") or rs.body
    return {"form_action": local(form.get("action")), "fields": fields,
            "post": {"status": status, "final": final,
                     "h1": text(rs.select_one("h1")), "text": text(body)}}


# ---------------------------------------------------------------- API
def api():
    def get(path):
        status, _, body = fetch(path, headers={"Accept": "application/json"})
        return {"status": status, "body": json.loads(body)}
    def all_pages(extra=""):
        items, offset = [], 0
        while True:
            r = get(f"/api/v2/pages/?limit=20&offset={offset}{extra}")
            items += r["body"]["items"]
            offset += 20
            if offset >= r["body"]["meta"]["total_count"]:
                return {"status": r["status"], "total_count": r["body"]["meta"]["total_count"],
                        "items": items}
    out = {"list_default": get("/api/v2/pages/"),
           "list_over_limit": get("/api/v2/pages/?limit=100"),
           "list_all": all_pages(),
           "list_all_fields": all_pages("&fields=*"),
           "detail": {}}
    for item in out["list_all"]["items"]:
        out["detail"][str(item["id"])] = get(f"/api/v2/pages/{item['id']}/")
    return out


if __name__ == "__main__":
    order, menus = crawl()
    save("menu", {"reachable_from_home": order, "menu_per_page": menus})
    save("blog", blog())
    save("breads", breads())
    save("locations", locations())
    save("search", search())
    save("api_pages", api())
    save("contact", contact())  # 마지막: DB에 제출 한 건을 남긴다
