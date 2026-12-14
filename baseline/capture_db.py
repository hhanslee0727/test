"""DB의 페이지와 이미지를 그대로 기록한다 (notes/request.md '데이터').

    python baseline/capture_db.py baseline/<판>

Wagtail 2.x(wagtail.core)와 3+(wagtail) 양쪽에서 돌도록 import를 나눴다.
렌디션·리비전·검색 기록처럼 실행 중에 생기는 것은 기록하지 않는다.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")
import warnings
warnings.filterwarnings("ignore")

import django
django.setup()

from django.conf import settings
from django.db import models

try:
    from wagtail.models import Page, Site  # Wagtail 3+
except ImportError:
    from wagtail.core.models import Page, Site  # Wagtail 2.x
from wagtail.images import get_image_model

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

# Page 공통 필드 중 저장·발행 때마다 바뀌거나 버전마다 생기고 없어지는 것
VOLATILE = {"latest_revision_created_at", "last_published_at", "first_published_at",
            "live_revision", "latest_revision", "draft_title", "locked", "locked_at",
            "locked_by", "has_unpublished_changes", "url_path", "search_description_v2"}


def plain(v):
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if hasattr(v, "isoformat"):
        return v.isoformat()
    if hasattr(v, "raw_data"):  # StreamValue
        return json.loads(json.dumps(list(v.raw_data), default=str))
    return str(v)


def fields_of(obj):
    out = {}
    for f in obj._meta.concrete_fields:
        if f.name in VOLATILE or f.name.endswith("_ptr"):
            continue
        out[f.name] = plain(getattr(obj, f.attname))
    for f in obj._meta.many_to_many:
        try:
            out[f.name] = sorted(str(x) for x in getattr(obj, f.name).all())
        except Exception:
            pass
    return out


def child_rows(page):
    """ParentalKey/ForeignKey로 페이지에 달린 하위 행 (영업시간, 저자, 태그, 양식 필드 …)."""
    out = {}
    for rel in page._meta.related_objects:
        if rel.one_to_many and not rel.related_model._meta.abstract:
            name = rel.get_accessor_name()
            if rel.related_model is Page or issubclass(rel.related_model, Page):
                continue
            try:
                rows = getattr(page, name).all()
            except Exception:
                continue
            if rel.related_model._meta.model_name in ("formsubmission", "pagelogentry",
                                                       "pagerevision", "revision", "pagesubscription",
                                                       "comment", "workflowstate", "pageviewrestriction",
                                                       "groupapprovaltask", "pagelock"):
                continue
            data = []
            for r in rows:
                d = fields_of(r)
                d.pop("id", None)
                d.pop(rel.field.name, None)
                data.append(d)
            if data:
                out[name] = data
    return out


def pages():
    out = []
    for p in Page.objects.all().order_by("path"):
        sp = p.specific
        out.append({
            "id": p.id, "path": p.path, "depth": p.depth, "url": p.url,
            "type": f"{sp._meta.app_label}.{sp._meta.model_name}",
            "fields": fields_of(sp),
            "children": child_rows(sp),
        })
    return out


def images():
    Image = get_image_model()
    out = []
    for im in Image.objects.all().order_by("id"):
        path = Path(settings.MEDIA_ROOT) / im.file.name
        out.append({
            "id": im.id, "title": im.title, "file": im.file.name,
            "width": im.width, "height": im.height,
            "focal_point": [im.focal_point_x, im.focal_point_y,
                            im.focal_point_width, im.focal_point_height],
            "collection": im.collection.name,
            "tags": sorted(t.name for t in im.tags.all()),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None,
        })
    return out


def sites():
    return [{"hostname": s.hostname, "port": s.port, "root_page": s.root_page_id,
             "is_default": s.is_default_site, "site_name": s.site_name}
            for s in Site.objects.all().order_by("id")]


def dump(name, obj):
    (OUT / f"{name}.json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("saved", name)


dump("db_pages", pages())
dump("db_images", images())
dump("db_sites", sites())
