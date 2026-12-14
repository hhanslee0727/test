# 차이 — Wagtail 2.16 → 8.1 · Django 4.0 → 6.0 · Python 3.10 → 3.12

조사일 2026-12-14. 아직 아무것도 고치지 않았다.

근거 표기
- `경로:줄` — 이 저장소의 파일 (저장소 루트 기준)
- `[wagtail 8.1] 경로:줄` · `[django 6.0] 경로:줄` · `[debug-toolbar 9.0]` · `[wagtailfontawesome 1.2.1]` — PyPI에서 받은 배포 파일(휠) 안의 파일
- `[wagtail 2.16] 경로:줄` — 지금 `.venv`에 깔린 판
- `[PyPI]` — https://pypi.org/pypi/<패키지>/<판>/json 의 requires_python · requires_dist · classifiers

## 1. 올리기를 막는 것 — 패키지와 요구 판 범위

| 패키지 | 지금 묶인 판 (근거) | 그 판이 요구·지원하는 범위 [PyPI] | 목표(Py 3.12 · Django 6.0 · Wagtail 8.1)에 맞는 판 [PyPI] | 판정 |
|---|---|---|---|---|
| Python | 3.10.2 (`runtime.txt:1`), 3.9 (`Dockerfile:1,33`) | — | Django 6.0: `Requires-Python >=3.12` [django 6.0 METADATA] | 막음 |
| Django | `>=4.0,<4.1` (`requirements/base.txt:1`) | 4.0.10: Python 3.8–3.10 | 6.0: Python ≥3.12 | 막음 |
| wagtail | `>=2.16,<2.17` (`requirements/base.txt:3`) | 2.16.3: `Django>=3.2,<4.1`, Python ≥3.7 | 8.1: `Django>=5.2`, Python ≥3.11, classifiers Django 5.2·6.0·6.1 [wagtail 8.1 METADATA] | 막음 |
| django-debug-toolbar | `>=3.2,<4` (`requirements/base.txt:5`) | 3.8.1: `django>=3.2.4`, classifiers Django 3.2–4.1 | 9.0.0: `django>=5.2`, Python ≥3.10, classifiers 5.2·6.0·6.1 | 막음 (판 묶음을 풀어야 함) |
| wagtailfontawesome | `>=1.1.3,<1.2` (`requirements/base.txt:4`) | 메타데이터는 `wagtail>=1.4.0`뿐 | 최신 1.2.1도 코드가 `wagtail.core`(`wagtail_hooks.py:11`, `blocks.py:1`), `wagtail.wagtailcore`(`wagtail_hooks.py:13`), `pkg_resources`(`wagtail_hooks.py:2`)를 import [wagtailfontawesome 1.2.1]. 8.1에는 `wagtail/core/`가 없음 [wagtail 8.1] | 막음 (맞는 판이 없음 → 빼고 Font Awesome을 직접 넣어야 함) |
| django-dotenv | `==1.4.1` (`requirements/base.txt:2`) | classifiers Python 3.2–3.4, 범위 제약 없음 | 최신 1.4.2도 같음 | 확인 필요 (설치 뒤 import 해 봐야 함) |
| elasticsearch | `==5.5.3` (`requirements/production.txt:2`) | classifiers Python 3.2–3.6 | 9.6.1: Python ≥3.10. 8.1 백엔드는 database·ES 7·8·9·OpenSearch 2·3뿐, `elasticsearch5` 없음 [wagtail 8.1] `wagtail/search/backends/` | 운영 막음 (`bakerydemo/settings/production.py:51,54`) |
| whitenoise | `>=5.0,<5.1` (`requirements/production.txt:7`) | 5.0.1: classifiers Django 1.11–3.0, Python 3.5–3.8 | 6.12.0: Python ≥3.10, classifiers Django 4.2–6.0 | 운영 막음 |
| django-storages | `>=1.8,<1.9` (`requirements/production.txt:10`) | 1.8: classifiers Django 1.11–3.0, Python 3.4–3.7 | 최신 1.14.6: `Django>=3.2`, classifiers Django 5.1까지·Python 3.12까지 — **Django 6.0 표기 없음** | 운영 막음 / 6.0 지원은 확인 필요 |
| boto3 · botocore | `==1.9.189` · `>=1.12.33,<1.13` (`requirements/production.txt:8,12`) | classifiers Python 3.3–3.7 | 1.44.23: Python ≥3.10 (boto3는 botocore와 같은 판 필요) | 운영 막음 |
| google-cloud-storage | `==1.20.0` (`requirements/production.txt:9`) | classifiers Python 3.5–3.7 | 3.18.1: Python ≥3.10 | 운영 막음 |
| dj-database-url | `==0.4.1` (`requirements/production.txt:4`) | classifiers Python 3.2–3.5 | 3.1.2: `django>=4.2`, classifiers Django 6 | 운영 막음 |
| django-redis | `==5.2.0` (`requirements/production.txt:14`) | `Django>=2.2`, classifiers Django 2.2–4.0 | 7.0.0: `Django>=5.2,<7.0` | 운영 막음 |
| django_cache_url | `==2.0.0` (`requirements/production.txt:15`) | classifiers Python 3.3–3.5 | 3.4.6: classifiers Django 4.2·5.2·6.0 | 운영 막음 |
| psycopg2 | `>=2.7,<3.0` (`requirements/production.txt:6`) | 범위 안 2.9.13: Python ≥3.10, classifiers 3.12 포함 | 범위 안에서 해결 | 막지 않음 |
| uwsgi | `>=2.0.17,<2.1` (`requirements/production.txt:5`) | PyPI에 Python·Django 범위 정보 없음 | — | 확인 필요 (빌드해 봐야 함) |
| aws-requests-auth | `==0.4.0` (`requirements/production.txt:13`) | 범위 정보 없음 | 0.4.3: `requests>=0.14.0` | 확인 필요 |

Wagtail 8.1이 함께 올리는 패키지 (우리 파일은 묶지 않음, pip가 올림) [wagtail 8.1 METADATA]:
django-modelcluster `>=6.5,<7` (지금 5.3) · django-taggit `>=5.0,<7` (지금 2.1.0) · django-treebeard `>=4.8,<6` (지금 4.7.1) · djangorestframework `>=3.18,<4` (지금 3.15.1) · django-filter `>=23.3` (지금 21.1) · beautifulsoup4 `>=4.13.3,<5` (지금 4.9.3) · 새로 django-ninja `>=1.6.3,<2` · pydantic `>=2,<3` · django-tasks `>=0.9,<0.13` · modelsearch `>=1.3.2,<1.4`.
지금 판은 `.venv`의 `pip list` 출력 기준.

## 2. 올리기를 막는 것 — 코드

| # | 막는 것 | 근거 (우리 코드) | 근거 (새 판) |
|---|---|---|---|
| 1 | `wagtail.core` import | `bakerydemo/settings/base.py:60`, `bakerydemo/urls.py:9`, `bakerydemo/base/models.py:16-17`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9,11`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/search/views.py:5`, `bakerydemo/base/management/commands/load_initial_data.py:8` | [wagtail 8.1] 휠에 `wagtail/core/` 없음 |
| 2 | 우리 앱의 옛 마이그레이션이 `wagtail.core` import → `migrate`가 돌지 않음 | `bakerydemo/base/migrations/0001_initial.py:8-9`, `bakerydemo/base/migrations/0002_auto_20170329_0055.py:6-7`, `bakerydemo/blog/migrations/0001_initial.py:10-11`, `bakerydemo/blog/migrations/0003_auto_20170329_0055.py:6`, `bakerydemo/breads/migrations/0001_initial.py`, `bakerydemo/breads/migrations/0003_auto_20170329_0055.py`, `bakerydemo/locations/migrations/0001_initial.py`, `bakerydemo/locations/migrations/0003_auto_20170329_0055.py` (`grep -rln "wagtail\.core" bakerydemo/*/migrations` 출력) | 위와 같음 |
| 3 | 편집 패널 모듈·클래스가 사라짐 | `bakerydemo/base/models.py:8-19`, `bakerydemo/blog/models.py:13,16,18,38`, `bakerydemo/breads/models.py:7-8,14`, `bakerydemo/locations/models.py:10,13` | [wagtail 8.1] `wagtail/admin/edit_handlers.py`·`wagtail/snippets/edit_handlers.py` 없음. `wagtail/images/edit_handlers.py`는 남았지만 `ImageFieldComparison`뿐(전체 16줄). `class StreamFieldPanel`은 휠 어디에도 없음 |
| 4 | modeladmin이 사라짐 | `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2,71-72` | [wagtail 8.1] `wagtail/contrib/modeladmin/` 없음 |
| 5 | 검색어 기록 `Query`가 옮겨짐 → `urls.py`가 읽히다 멈춰 사이트 전체가 안 뜸 | `bakerydemo/search/views.py:6,38-41` | [wagtail 8.1] `wagtail/search/models.py`에는 `IndexEntry`뿐(10줄), `Query`는 `wagtail/contrib/search_promotions/models.py:12` (`get` 53줄, `add_hit` 21줄) |
| 6 | Font Awesome 템플릿 태그 → 모든 화면 오류 | `bakerydemo/templates/includes/head.html:30-31`, `bakerydemo/settings/base.py:65` | 1장 wagtailfontawesome 줄 |
| 7 | debug-toolbar를 무조건 씀 | `bakerydemo/settings/base.py:66,78`, `bakerydemo/urls.py:5,24` | [debug-toolbar 9.0] `debug_toolbar/urls.py:5`는 남아 있음 → 판만 올리면 됨 |
| 8 | 초기 데이터가 옮겨진 모델을 가리킴 → 새 셋업의 `load_initial_data` 실패 | `bakerydemo/base/fixtures/bakerydemo.json:1142,1149,1156` (`wagtailsearch.query`), 같은 파일의 `wagtailsearch.querydailyhits` 3건 | 5번과 같음 |
| 9 | 운영 저장소 설정이 **오류 없이 무시**됨 | `bakerydemo/settings/production.py:92` (`STATICFILES_STORAGE`), `:101,110` (`DEFAULT_FILE_STORAGE`) | [django 6.0] `django/conf/global_settings.py`에 두 설정이 없고 `STORAGES`(274줄)만 있음 |
| 10 | ES5 검색 백엔드 | `bakerydemo/settings/production.py:51,54` | 1장 elasticsearch 줄 |
| 11 | 관리자 알림 메일 링크 설정 이름 | `bakerydemo/settings/dev.py:8`, `bakerydemo/settings/production.py:34` (`BASE_URL`) | [wagtail 8.1] `wagtail/admin/utils.py:12-14`는 `WAGTAILADMIN_BASE_URL`만 읽음 → 메일 링크가 빔 (사이트는 뜸) |

## 3. 유지할 기능(notes/keep.md)마다 위험

| keep.md | 위험 | 왜 | 근거 | 비교할 기준선 |
|---|---|---|---|---|
| 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 낮음 (2장 1·6번이 풀린 뒤) | 메뉴는 `in_menu()`·`live()`·`find_for_request`로 만드는데 8.1에도 있음. ☰는 저장소 안의 Bootstrap·jQuery라 업그레이드와 상관없음 | `bakerydemo/base/templatetags/navigation_tags.py:12-55`; [wagtail 8.1] `wagtail/query.py:318,333`, `wagtail/models/sites.py:150`; `bakerydemo/templates/base.html:42-43`, `bakerydemo/templates/includes/header.html:8` | `baseline/wagtail-2.16/menu.json` |
| 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 중간 | 전체 목록은 `-date_published`로 정렬해 안전함. 태그 목록은 정렬이 없어 DB가 주는 순서라 판이 바뀌면 달라질 수 있음. 태그 주소의 `@route`는 8.1에도 있음. taggit이 2.1에서 5 이상으로 올라감 | `bakerydemo/blog/models.py:170-175` (전체), `:206-210` (태그, 정렬 없음), `:181-182` (route); [wagtail 8.1] `wagtail/contrib/routable_page/models.py:46` (`route = re_path`); 1장 끝 taggit 줄 | `baseline/wagtail-2.16/blog.json` |
| 빵: 빵마다 원산지와 종류가 보인다 | 낮음 | 평범한 FK 두 개와 템플릿 출력뿐임. 편집 패널(2장 3번)만 고치면 됨 | `bakerydemo/breads/models.py:104-122`, `bakerydemo/templates/breads/bread_page.html:32-43` | `baseline/wagtail-2.16/breads.json` |
| 매장: 영업시간과 영업 상태 문구가 보인다 | 낮음 | 시각 표시는 Django 지역화를 따르는데, Django 5부터 `USE_L10N`이 없어지고 늘 켜짐. 지금도 True라 같음. 영업 상태 판정(`datetime.now()`)은 업그레이드와 상관없음 | `bakerydemo/settings/base.py:152`; [django 6.0] `django/conf/global_settings.py`에 `USE_L10N` 없음; `bakerydemo/templates/locations/location_page.html:22-26,44-58`, `bakerydemo/locations/models.py:184-197` | `baseline/wagtail-2.16/locations.json` (상태 문구는 기록한 시각 기준) |
| 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | 높음 | 8.1은 검색 엔진이 별도 패키지 `modelsearch`라 결과·순서가 바뀔 수 있음. `Query` 이동(2장 5번)도 이 화면에서 쓰임 | `bakerydemo/search/views.py:26-41`; [wagtail 8.1] `wagtail/search/index.py:1` (`from modelsearch.index import *`), `wagtail/search/models.py:3` | `baseline/wagtail-2.16/search.json` |
| 문의: 문의를 보내면 감사 화면이 뜬다 | 중간 | 감사 화면을 고르는 방식은 남아 있음. 다만 저장 형식(`form_data`)이 JSONField로 바뀌고, Django 6은 입력칸에 `aria-*` 속성을 붙여 HTML이 달라짐 | `bakerydemo/base/models.py:342-367`, `bakerydemo/templates/base/form_page.html:27-37`, `bakerydemo/templates/base/form_page_landing.html:10`; [wagtail 8.1] `wagtail/contrib/forms/models.py:221-223,355,364`, `wagtail/contrib/forms/migrations/0005_alter_formsubmission_form_data.py:17`; [django 6.0] `django/forms/boundfield.py:295-300` | `baseline/wagtail-2.16/contact.json` |
| 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 | 중간 | 항목 이름 목록은 2.16과 같음. 8.1은 `show_in_menus`·`seo_title`·`search_description`을 Page에 그 필드가 있을 때만 넣는데, 8.1 Page에 있음. `site` 쿼리 인자가 새로 생김. 값(`detail_url`·`html_url`의 호스트는 Site 기록에서 나옴)은 실제로 비교해야 앎 | `bakerydemo/api.py:13-15`; [wagtail 2.16] `wagtail/api/v2/views.py:376-407`; [wagtail 8.1] `wagtail/api/v2/views.py:479-528`, `wagtail/models/pages.py:2244,2283,2292` | `baseline/wagtail-2.16/api_pages.json` |
| 데이터: DB의 페이지와 이미지가 그대로다 | 높음 | 리비전 모델 이름이 바뀌고(PageRevision → Revision), 본문(StreamField)이 JSON 저장이 되며, 이미지에 description 필드가 생기는 마이그레이션이 데이터를 다시 씀. 기준선과 비교할 때는 새로 생긴 필드를 걸러야 함 | 본문 필드 `bakerydemo/base/models.py:124,174,306,350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`; [wagtail 8.1] `wagtail/migrations/0070_rename_pagerevision_revision.py:27-29`, `wagtail/fields.py:111-118`, `wagtail/images/migrations/0027_image_description.py` | `baseline/wagtail-2.16/db_pages.json`, `db_images.json` |

## 4. keep.md 밖이지만 깨지는 것

| 무엇 | 근거 |
|---|---|
| 바닥글의 GitHub·Twitter·링크 아이콘 (Font Awesome CSS를 wagtailfontawesome가 넣음) | `bakerydemo/templates/includes/footer.html:10-27`, `bakerydemo/templates/includes/head.html:30-31` |
| 관리자 메뉴 "Bread Categories"·"Bakery Misc" (2장 4번을 대체하면서 바뀜) | `bakerydemo/base/wagtail_hooks.py:24-72` |
| 관리자 아이콘 `fa-*` 이름 | `bakerydemo/base/blocks.py:59,66`, `bakerydemo/base/wagtail_hooks.py:43,51,64` |

## 5. 확인해 보니 괜찮은 것

| 무엇 | 근거 |
|---|---|
| Django 6에서 id 기본값이 BigAutoField로 바뀌지만, 우리는 AutoField를 명시함 | [django 6.0] `django/conf/global_settings.py:440`; `bakerydemo/settings/base.py:91` |
| 블로그 태그 주소 `@route` | [wagtail 8.1] `wagtail/contrib/routable_page/models.py:46` |
| DB 마이그레이션 사슬이 8.1에 끊기지 않고 남아 있음 (`wagtailcore` 0001~0098, 묶음판 `0001_squashed_0016`도 함께) | [wagtail 8.1] `wagtail/migrations/` (100개) |
| 검색어 기록을 search_promotions로 옮기는 데이터 마이그레이션이 있음 | [wagtail 8.1] `wagtail/contrib/search_promotions/migrations/0004_copy_queries.py` |
