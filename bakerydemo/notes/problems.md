# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

쓴 날 2026-12-14. 출처는 `notes/gap.md`(차이 분석)이고, 공식 문서에서 새로 확인한 것만 근거에 더했다.
올릴 문제는 아직 고르지 않았다. 코드는 아무것도 고치지 않았다.

- **올린 기준**: gap.md에서 ① 올리기를 막는 줄, ② `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄.
- **근거 표기**: `경로:줄`은 이 저장소 파일(저장소 루트 기준). `[wagtail 8.1] 경로:줄`처럼 쓴 것은 PyPI에서 받은 배포 파일(휠) 안의 파일. `[PyPI]`는 그 판의 공개 메타데이터. 공식 문서는 주소를 단다. 직접 확인하지 못한 것은 「추측」이라고 적는다.
- **기준선**: `baseline/wagtail-2.16/` (2.16에서 기록한 화면·API·DB). 다시 기록하려면:
  ```
  .venv\Scripts\python baseline\capture_db.py baseline\<새 판>
  .venv\Scripts\python baseline\capture_http.py http://127.0.0.1:8040 baseline\<새 판>
  git diff --no-index baseline\wagtail-2.16\<파일>.json baseline\<새 판>\<파일>.json
  ```
  지금은 비교 스크립트가 없어서 `git diff`로 눈으로 비교한다. `locations.json`의 영업 상태 문구는 기록한 시각에 따라 달라진다. `capture_http.py`는 문의를 실제로 한 건 보낸다.

## 한눈에

| ID | 문제 | 종류 | keep.md 기능 | 함께 풀 문제 |
|---|---|---|---|---|
| P-01 | Python 3.10 → 3.12 | 막음 | 전부 | P-02 |
| P-02 | Django·Wagtail 판 묶음과 올리는 길 | 막음 | 전부 | P-01, P-03~P-09 |
| P-03 | django-debug-toolbar `<4` | 막음 | 전부 | P-02 |
| P-04 | wagtailfontawesome에 맞는 판이 없음 (`head.html` 포함) | 막음 | 메뉴·블로그·빵·매장·검색·문의 (모든 화면) | P-02, P-05 |
| P-05 | 앱 코드의 `wagtail.core` import | 막음 | 전부 | P-06, P-07 |
| P-06 | 우리 마이그레이션의 `wagtail.core` import | 막음 | 데이터 | P-05, P-12 |
| P-07 | 편집 패널 API가 사라짐 | 막음 | 전부 | P-05 |
| P-08 | modeladmin이 사라짐 | 막음 | 전부 (서버가 안 뜸) | P-02 |
| P-09 | 검색어 기록 `Query` import | 막음 | 검색 (그리고 전부) | P-10, P-11 |
| P-10 | 검색 결과·순서가 바뀔 수 있음 | 깨뜨림 | 검색 | P-09 |
| P-11 | 초기 데이터 fixture가 새 판에서 안 읽힘 | 막음 (새 셋업) | 데이터 | P-09 |
| P-12 | 본문·리비전 마이그레이션이 데이터를 다시 씀 | 깨뜨림 | 데이터 | P-02, P-06 |
| P-13 | 블로그 태그별 목록에 정렬이 없음 | 깨뜨림 | 블로그 | — |
| P-14 | API 응답 값 | 깨뜨림 | 외부 연동 API | P-12 |
| P-15 | 문의 메일 보내기와 저장 형식 | 깨뜨림 (「추측」) | 문의 | P-02 |
| P-16 | 운영 패키지 판 | 막음 (운영 배포) | — (운영 환경의 전부) | P-17 |
| P-17 | 운영 설정 (저장소 설정이 무시됨, ES5 백엔드) | 막음 (운영 배포) | — (운영 환경의 전부) | P-16 |

## 함께 풀어야 하는 묶음

- **묶음 A — 판마다 서버를 다시 띄우기: P-02 · P-03 · P-04 · P-05 · P-07 · P-08 · P-09.** 공식 문서는 "We recommend upgrading one feature release at a time"라고 한다([Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html)). 판마다 아래가 동시에 풀려야 서버가 뜬다.
  - Wagtail 5.0: `wagtail.core`와 편집 패널이 지워진다(P-05·P-07). wagtailfontawesome도 같이 멈춘다(P-04).
  - Django 4.2로 갈 때: debug-toolbar 3.8.1이 Django 4.1까지만 지원한다(P-03).
  - Wagtail 6.0: modeladmin(P-08)과 `wagtail.search`의 `Query`(P-09)가 지워진다.
- **묶음 B — 판 순서: P-01 · P-02.** Django 4.0은 Wagtail 4.2까지, Python 3.12는 Wagtail 5.2부터, Django 6.0은 Wagtail 7.2부터 지원한다. 8.1은 Python 3.10을 지원하지 않는다. 그래서 Python은 Wagtail 5.2와 8.0 사이에서 올려야 한다.
- **묶음 C — 마이그레이션: P-05 · P-06 · P-12.** 우리 마이그레이션의 import가 고쳐져야(P-06) `migrate`가 돌고, 그래야 본문 데이터 마이그레이션(P-12)이 돈다. 본문 마이그레이션은 Wagtail 5.x 단계 안에서 해야 한다.
- **묶음 D — 검색어 모델 이동: P-09 · P-10 · P-11.** 원인이 같다(`Query`가 search_promotions로 옮겨짐).
- **묶음 E — 운영: P-16 · P-17.** 패키지를 올리면 설정 이름도 같이 바꿔야 한다.

---

## P-01 Python 3.10 → 3.12
- **무엇**: 런타임과 Docker 이미지가 옛 Python이다.
- **종류**: 막음
- **근거**
  - `runtime.txt:1` (`python-3.10.2`), `Dockerfile:1,33` (`python:3.9-slim`, `python3.9 -m venv`)
  - [Django 6.0 노트](https://docs.djangoproject.com/en/stable/releases/6.0/): "Django 6.0 supports Python 3.12, 3.13, and 3.14."
  - [Wagtail 8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html): "Python 3.10 is no longer supported"
  - 이 PC에는 Python 3.10·3.14만 있다 (`py -0p` 출력). 키트 `setup/kit.json`의 `python_new`는 3.12.16
- **함께 풀 문제**: P-02 (묶음 B)
- **완료 상태**: `.venv`, `runtime.txt`, `Dockerfile`이 모두 Python 3.12를 쓴다.
- **확인 방법**
  - `.venv\Scripts\python --version` → `Python 3.12.x`
  - `git grep -nE "python-3\.(9|10)|python:3\.9|python3\.9" -- runtime.txt Dockerfile` → 0줄

## P-02 Django·Wagtail 판 묶음과 올리는 길
- **무엇**: 요구 사항 파일이 Django 4.0, Wagtail 2.16에 묶여 있다.
- **종류**: 막음
- **근거**
  - `requirements/base.txt:1` (`Django>=4.0,<4.1`), `:3` (`wagtail>=2.16,<2.17`)
  - [PyPI] wagtail 2.16.3은 `Django>=3.2,<4.1`. wagtail 8.1은 `Django>=5.2`·Python ≥3.11
  - [지원 표](https://docs.wagtail.org/en/stable/releases/upgrading.html): 2.16 = Django 3.2·4.0. 4.2 = Django 3.2·4.0·4.1. 5.2 LTS = Python 3.12 추가. 7.2 = Django 6.0 추가. 8.1 = Django 5.2·6.0·6.1, Python 3.11–3.15
  - 같은 문서: "We recommend always carrying out upgrades to Django and Python as a separate step from upgrading Wagtail." 그리고 "Before continuing with the upgrade, make a backup of your database."
- **함께 풀 문제**: P-01, 묶음 A 전부
- **완료 상태**: wagtail 8.1.x와 Django 6.0.x가 깔려 있고 의존성이 깨진 것이 없다. 거쳐 간 판마다 `migrate`를 했다.
- **확인 방법**
  - `.venv\Scripts\python -m pip list` → `wagtail 8.1.x`, `Django 6.0.x`
  - `.venv\Scripts\python -m pip check` → `No broken requirements found.`
  - `.venv\Scripts\python manage.py migrate --check` → 할 마이그레이션이 없어 종료 코드 0

## P-03 django-debug-toolbar `<4`
- **무엇**: debug-toolbar가 3.x에 묶여 있고, 코드가 운영에서도 무조건 불러온다.
- **종류**: 막음
- **근거**
  - `requirements/base.txt:5` (`django-debug-toolbar>=3.2,<4`)
  - `bakerydemo/urls.py:5,24`, `bakerydemo/settings/base.py:66,78`
  - [PyPI] 3.8.1은 Django 3.2–4.1 표기. 9.0.0은 `django>=5.2`, Django 5.2·6.0·6.1 표기
- **함께 풀 문제**: P-02 (Django 4.2로 가는 단계에서 막힘)
- **완료 상태**: Django 6.0을 지원하는 판이 깔려 있고, 서버가 오류 없이 뜬다.
- **확인 방법**
  - `.venv\Scripts\python -m pip check` → 깨진 것 없음
  - `.venv\Scripts\python manage.py check` → `System check identified no issues`

## P-04 wagtailfontawesome에 맞는 판이 없음
- **무엇**: 패키지 자체가 새 Wagtail에서 돌지 않는다. 모든 화면의 `<head>`에서 이 템플릿 태그를 쓴다.
- **종류**: 막음. 모든 화면이 멈추므로 메뉴·블로그·빵·매장·검색·문의가 다 깨진다.
- **근거**
  - `requirements/base.txt:4`, `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31`
  - [wagtailfontawesome 1.2.1] (최신판) `wagtail_hooks.py:2` (`pkg_resources`), `:11` (`wagtail.core`), `:13` (`wagtail.wagtailcore`), `blocks.py:1` (`wagtail.core.blocks`)
  - [Wagtail 5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html): "The modules `wagtail.core`… are removed"
- **함께 풀 문제**: P-02, P-05. 바닥글 아이콘(올리지 않은 줄 U-11)도 같은 CSS를 쓴다.
- **완료 상태**: 이 패키지 없이 모든 화면이 뜨고, Font Awesome CSS는 다른 방법으로 들어간다.
- **확인 방법**
  - `git grep -n -i fontawesome -- bakerydemo requirements` → 0줄 (새로 넣은 CSS 파일 이름은 빼고)
  - `capture_http.py` 결과의 `menu.json`에서 `reachable_from_home` 38개가 모두 `"status": 200`

## P-05 앱 코드의 `wagtail.core` import
- **무엇**: Wagtail 3.0에서 이름이 바뀌고 5.0에서 지워진 모듈을 쓴다.
- **종류**: 막음 (모든 기능)
- **근거**
  - `bakerydemo/settings/base.py:60`, `bakerydemo/urls.py:9`, `bakerydemo/base/models.py:16-17`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9,11`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/templatetags/navigation_tags.py:3`, `bakerydemo/search/views.py:5`, `bakerydemo/base/management/commands/load_initial_data.py:8`
  - [wagtail 8.1] 휠에 `wagtail/core/`가 없다
  - [Wagtail 3.0 노트](https://docs.wagtail.org/en/stable/releases/3.0.html): "All other modules under `wagtail.core` can now be found under `wagtail`"
  - [5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html): 지워짐
- **함께 풀 문제**: P-06 (같은 이름 바꾸기), P-07 (같은 파일들)
- **완료 상태**: 앱 코드와 설정에 `wagtail.core`가 없다.
- **확인 방법**
  - `git grep -n "wagtail\.core" -- bakerydemo ":!bakerydemo/*/migrations"` → 0줄
  - 3.0 노트가 권하는 `.venv\Scripts\wagtail updatemodulepaths --list` → 남은 파일 없음 (이 명령이 8.1에도 남아 있는지는 「추측」)

## P-06 우리 마이그레이션의 `wagtail.core` import
- **무엇**: 앱 마이그레이션 파일이 지워진 모듈을 import해서 `migrate`가 돌지 않는다.
- **종류**: 막음 (데이터)
- **근거**
  - `bakerydemo/base/migrations/0001_initial.py:8-9`, `bakerydemo/base/migrations/0002_auto_20170329_0055.py:6-7`, `bakerydemo/blog/migrations/0001_initial.py:10-11`, `bakerydemo/blog/migrations/0003_auto_20170329_0055.py:6`, `bakerydemo/breads/migrations/0001_initial.py`, `bakerydemo/breads/migrations/0003_auto_20170329_0055.py`, `bakerydemo/locations/migrations/0001_initial.py`, `bakerydemo/locations/migrations/0003_auto_20170329_0055.py`
  - 파일 목록은 `grep -rln "wagtail\.core" bakerydemo/*/migrations` 출력이다
  - 근거 문서는 P-05와 같다. `updatemodulepaths`가 마이그레이션 파일도 고치는지는 노트에 없어서 「추측」
- **함께 풀 문제**: P-05, P-12 (묶음 C)
- **완료 상태**: 마이그레이션에도 `wagtail.core`가 없고, `migrate`가 돈다.
- **확인 방법**
  - `git grep -n "wagtail\.core" -- "bakerydemo/*/migrations"` → 0줄
  - `.venv\Scripts\python manage.py migrate --plan` → ImportError 없이 목록이 나온다

## P-07 편집 패널 API가 사라짐
- **무엇**: `wagtail.admin.edit_handlers` 모듈과 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`을 쓴다. 모델 파일을 못 읽어서 사이트도 안 뜬다.
- **종류**: 막음 (모든 기능)
- **근거**
  - `bakerydemo/base/models.py:8-19` (사용처 60, 129-130, 253, 261, 265, 320-321, 356-357)
  - `bakerydemo/blog/models.py:13,16,18,38,82-83,156`, `bakerydemo/breads/models.py:7-8,14,127-128,174`, `bakerydemo/locations/models.py:10,13,123,169-170`
  - [wagtail 8.1] `wagtail/admin/edit_handlers.py`·`wagtail/snippets/edit_handlers.py`가 없다. `wagtail/images/edit_handlers.py`(16줄)에는 `ImageFieldComparison`뿐이다
  - [3.0 노트](https://docs.wagtail.org/en/stable/releases/3.0.html): "should now be replaced with `FieldPanel`". [5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html): 지워짐
- **함께 풀 문제**: P-05 (같은 파일들)
- **완료 상태**: 모델이 `wagtail.admin.panels`의 `FieldPanel` 등만 쓴다. 관리자에서 각 페이지 편집 화면이 열린다.
- **확인 방법**
  - `git grep -nE "edit_handlers|ChooserPanel|StreamFieldPanel" -- bakerydemo ":!bakerydemo/*/migrations"` → 0줄
  - `.venv\Scripts\python manage.py check` → 문제 없음
  - 관리자(`/admin/`)에서 빵 한 페이지를 열어 저장해 본다

## P-08 modeladmin이 사라짐
- **무엇**: 앱 목록에 `wagtail.contrib.modeladmin`이 있어서 Wagtail 6.0부터 서버가 안 뜬다. 관리자 메뉴 두 개가 이것으로 만들어져 있다.
- **종류**: 막음 (서버가 안 떠서 keep.md 기능 전부)
- **근거**
  - `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2,24-72`
  - [wagtail 8.1] 휠에 `wagtail/contrib/modeladmin/`이 없다
  - [5.1 노트](https://docs.wagtail.org/en/stable/releases/5.1.html): deprecated. [6.0 노트](https://docs.wagtail.org/en/stable/releases/6.0.html): "The `wagtail.contrib.modeladmin` app has been removed." 대안은 외부 패키지 `wagtail-modeladmin` 또는 snippets
- **함께 풀 문제**: P-02 (6.0 단계). 관리자 메뉴 모양(올리지 않은 줄 U-12)도 같이 바뀐다.
- **완료 상태**: `wagtail.contrib.modeladmin`을 쓰지 않고 서버가 뜬다. 관리자에서 빵 분류(재료·종류·나라)와 People·Footer Text를 계속 편집할 수 있다.
- **확인 방법**
  - `git grep -n "wagtail.contrib.modeladmin" -- bakerydemo` → 0줄
  - 관리자 왼쪽 메뉴에서 그 다섯 목록이 열린다

## P-09 검색어 기록 `Query` import
- **무엇**: 검색 화면이 지워진 경로에서 `Query`를 import한다. `urls.py`가 이 뷰를 불러오므로 사이트 전체가 안 뜬다.
- **종류**: 막음 (검색, 그리고 전부)
- **근거**
  - `bakerydemo/search/views.py:6,38-41`
  - [wagtail 8.1] `wagtail/search/models.py`에는 `IndexEntry`뿐이고, `Query`는 `wagtail/contrib/search_promotions/models.py:12`에 있다
  - [5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html): "has been moved from the `search` application to the contrib application"
  - [6.0 노트](https://docs.wagtail.org/en/stable/releases/6.0.html): "no longer part of the `wagtail.search` module"
  - 필요한 앱 `wagtail.contrib.search_promotions`는 `bakerydemo/settings/base.py:44`에 이미 있다
- **함께 풀 문제**: P-10, P-11 (묶음 D)
- **완료 상태**: 검색 화면이 뜨고, 검색할 때마다 검색어 기록이 쌓인다.
- **확인 방법**
  - `/search/?q=bread`가 열린다
  - 관리자 "Reports" 또는 "Promoted search results"에서 방금 검색한 `bread`의 횟수가 늘어난다 (메뉴 이름은 판마다 달라질 수 있음 「추측」)

## P-10 검색 결과·순서가 바뀔 수 있음
- **무엇**: 8.1의 검색 엔진은 별도 라이브러리(modelsearch)다.
- **종류**: keep.md "검색: 검색하면 맞는 글 · 빵 · 매장이 나온다"를 깨뜨릴 수 있음
- **근거**
  - `bakerydemo/search/views.py:26-36`
  - [wagtail 8.1] `wagtail/search/index.py:1` (`from modelsearch.index import *`)
  - [7.2 노트](https://docs.wagtail.org/en/stable/releases/7.2.html): "now handled by the external Django Modelsearch library", "no configuration changes required to most existing projects"
  - 결과나 순서가 바뀌는지는 노트에 없어서 「추측」
- **함께 풀 문제**: P-09
- **완료 상태**: 기준선의 검색어 11개(`bread`, `yeast`, `baking`, `london`, `york`, `anpan`, `iceland`, `soda`, `france`, `sourdough`, `zzzz-no-match`)가 같은 글·빵·매장을 같은 순서로 돌려준다.
- **확인 방법**
  - `capture_http.py`를 다시 돌린 뒤 `git diff --no-index baseline\wagtail-2.16\search.json baseline\<새 판>\search.json` → 차이 없음
  - 화면에서는 `/search/?q=iceland`에 매장 6개와 블로그 1개가 나오는지 본다

## P-11 초기 데이터 fixture가 새 판에서 안 읽힘
- **무엇**: 새로 셋업할 때 쓰는 `load_initial_data`가 실패한다. 지금 DB는 영향이 없다.
- **종류**: 막음 (새 셋업의 데이터)
- **근거**
  - `bakerydemo/base/fixtures/bakerydemo.json:1142,1149,1156` (`wagtailsearch.query`), 같은 파일의 `wagtailsearch.querydailyhits` 3건. 모델이 옮겨졌다 (P-09 근거)
  - 같은 파일의 `wagtailcore.page` 31건 모두 `locale` 필드가 없다 (파일을 읽은 결과). 이 근거는 gap.md에는 없고 이번에 더했다
  - [7.3 노트](https://docs.wagtail.org/en/stable/releases/7.3.html): "Fixtures must now specify an explicit locale_id value."
  - `bakerydemo/base/management/commands/load_initial_data.py:41` (`loaddata`)
- **함께 풀 문제**: P-09 (묶음 D)
- **완료 상태**: 빈 DB에서 `migrate` 다음 `load_initial_data`가 끝나고, 그 결과가 기준선과 같다.
- **확인 방법**
  - DB 파일을 잠시 옮겨 두고(백업) `.venv\Scripts\python manage.py migrate` 다음 `.venv\Scripts\python manage.py load_initial_data` → 마지막 줄 `Awesome. Your data is loaded!`
  - `capture_db.py` 결과의 `db_pages.json`(31건)과 `db_images.json`(37건)이 기준선과 같다

## P-12 본문·리비전 마이그레이션이 데이터를 다시 씀
- **무엇**: 올리는 동안 마이그레이션이 페이지 본문과 리비전 표를 바꾼다.
- **종류**: keep.md "데이터: DB의 페이지와 이미지가 그대로다"를 깨뜨릴 수 있음
- **근거**
  - 본문 필드에 `use_json_field`가 없다: `bakerydemo/base/models.py:124,174,306,350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`
  - [3.0 노트](https://docs.wagtail.org/en/stable/releases/3.0.html): "should be updated to include the argument `use_json_field=True`"
  - [5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html): "StreamField definitions must include `use_json_field=True`"
  - [6.0 노트](https://docs.wagtail.org/en/stable/releases/6.0.html): "Wagtail 5.0 required older TextField-based streams to be migrated"
  - [4.0 노트](https://docs.wagtail.org/en/stable/releases/4.0.html): "The `PageRevision` model has been replaced with a generic `Revision` model." / [wagtail 8.1] `wagtail/migrations/0070_rename_pagerevision_revision.py:27-29`
  - [wagtail 8.1] `wagtail/images/migrations/0027_image_description.py` (이미지에 새 필드)
- **함께 풀 문제**: P-02 (5.x 단계에서 본문 마이그레이션), P-06 (묶음 C)
- **완료 상태**: 페이지 31개와 이미지 37개의 내용(본문 블록, 필드 값, 이미지 파일 해시)이 기준선과 같다. 새로 생긴 필드만 차이로 나온다.
- **확인 방법**
  - 단계마다 `.venv\Scripts\python manage.py makemigrations --check --dry-run` → `No changes detected`
  - `capture_db.py`를 다시 돌린 뒤 `git diff --no-index baseline\wagtail-2.16\db_pages.json baseline\<새 판>\db_pages.json`과 `db_images.json` → 새 필드 말고는 차이 없음
  - 화면에서는 블로그 글 하나와 About 페이지의 본문(제목·문단·사진·인용)이 그대로인지 본다

## P-13 블로그 태그별 목록에 정렬이 없음
- **무엇**: 블로그 전체 목록은 발행일 순으로 정렬하지만, 태그를 눌렀을 때의 목록은 정렬 없이 DB가 주는 순서를 쓴다.
- **종류**: keep.md "블로그: 글 목록의 순서가 그대로"를 깨뜨릴 수 있음
- **근거**
  - `bakerydemo/blog/models.py:206-210` (`get_posts`에 `order_by` 없음). 전체 목록은 `:170-175`에서 `-date_published`로 정렬
  - 판이 바뀌면 순서가 달라진다는 것은 「추측」
  - 태그 주소의 `@route`는 8.1에도 있다: [wagtail 8.1] `wagtail/contrib/routable_page/models.py:46` (`route = re_path`)
- **함께 풀 문제**: 없음
- **완료 상태**: `/blog/`와 태그 8개 화면의 글 순서가 기준선과 같다.
- **확인 방법**
  - `blog.json`을 기준선과 `git diff --no-index`로 비교 → `index.posts`와 `by_tag`의 순서가 같다
  - 화면에서는 `/blog/` 첫 글이 "The Great Icelandic Baking Show"이고, 태그를 누르면 그 태그의 글만 남는지 본다

## P-14 API 응답 값
- **무엇**: `/api/v2/pages/`의 항목 이름 목록은 8.1에서도 같다. 값이 같은지는 비교해 봐야 안다.
- **종류**: keep.md "외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다"를 깨뜨릴 수 있음
- **근거**
  - `bakerydemo/api.py:13-15`
  - 항목 목록: [wagtail 2.16] `wagtail/api/v2/views.py:376-407`, [wagtail 8.1] `wagtail/api/v2/views.py:479-528` (`site` 쿼리 인자가 새로 생김)
  - [8.1 노트](https://docs.wagtail.org/en/stable/releases/8.1.html): v2는 "remains available and supported in this release, with no changes"
  - [v3 이전 안내](https://docs.wagtail.org/en/stable/advanced_topics/api/v3/migration.html): 8.2에서 deprecated, 9.0에서 제거
  - `detail_url`·`html_url`의 호스트(`127.0.0.1:8000`)는 Site 기록에서 나온다 (`baseline/wagtail-2.16/api_pages.json`)
  - 값이 바뀌는 경로는 P-12(데이터)이고, 그 밖의 원인은 「추측」
- **함께 풀 문제**: P-12
- **완료 상태**: 목록(기본 응답, 20개 넘는 limit의 오류, 30개 전부, `fields=*`)과 상세 30개의 응답이 기준선과 같다.
- **확인 방법**
  - `git diff --no-index baseline\wagtail-2.16\api_pages.json baseline\<새 판>\api_pages.json` → 차이 없음
  - 화면에서는 `http://127.0.0.1:8040/api/v2/pages/`의 `total_count`가 30인지 본다

## P-15 문의 메일 보내기와 저장 형식
- **무엇**: 문의를 보내면 저장과 메일 발송이 끝나야 감사 화면이 뜬다. 메일 발송 코드와 저장 형식이 판마다 바뀌었다.
- **종류**: keep.md "문의: 문의를 보내면 감사 화면이 뜬다"를 깨뜨릴 수 있음 (「추측」. 깨진다는 직접 근거는 없다)
- **근거**
  - `bakerydemo/base/models.py:342-367` (`AbstractEmailForm`), `bakerydemo/templates/base/form_page.html:27-37`, `bakerydemo/templates/base/form_page_landing.html:10`
  - [3.0 노트](https://docs.wagtail.org/en/stable/releases/3.0.html): `form_data`가 `JSONField`로 바뀜. [wagtail 8.1] `wagtail/contrib/forms/migrations/0005_alter_formsubmission_form_data.py:17`
  - [Django 6.0 노트](https://docs.djangoproject.com/en/stable/releases/6.0/): "Email handling in Django now uses Python's modern email API". 선택 인자를 위치 인자로 넘기면 경고가 난다
  - [Django 5.0 노트](https://docs.djangoproject.com/en/stable/releases/5.0/): 입력칸에 `aria-describedby`·`aria-invalid`가 붙는다 (HTML만 바뀌고, 기능이 깨진다는 근거는 없음)
  - 감사 화면을 고르는 코드는 8.1에도 있다: [wagtail 8.1] `wagtail/contrib/forms/models.py:221-223`
- **함께 풀 문제**: P-02 (Django 6.0 단계)
- **완료 상태**: 문의를 보내면 감사 화면이 뜨고, 제출이 저장되며, 메일이 만들어진다(개발 환경에서는 콘솔에 출력).
- **확인 방법**
  - `/contact-us/`에서 다섯 칸을 채워 보낸다 → "Thanks! We've received your message…"가 보인다
  - 서버 콘솔에 제목 "Contact message from Wagtail Demo site" 메일이 찍힌다
  - 관리자 Forms에서 방금 보낸 제출이 보인다
  - `contact.json`을 기준선과 비교한다

## P-16 운영 패키지 판
- **무엇**: 운영용 패키지가 Python 3.12·Django 6을 지원하지 않는 판에 묶여 있다.
- **종류**: 막음 (운영 배포. 개발 서버의 keep.md 기능은 이것 때문에 깨지지 않음)
- **근거** (`requirements/production.txt`의 줄, [PyPI])

  | 줄 | 패키지 | 지금 범위 → 그 판이 지원하는 것 | Django 6을 지원하는 판 |
  |---|---|---|---|
  | `:2` | elasticsearch 5.5.3 | Python 3.2–3.6 | 9.6.1 (Python ≥3.10) |
  | `:4` | dj-database-url 0.4.1 | Python 3.2–3.5 | 3.1.2 (`django>=4.2`, Django 6 표기) |
  | `:7` | whitenoise 5.0 | Django 1.11–3.0 | 6.12.0 (Django 4.2–6.0) |
  | `:8,12` | boto3 1.9.189 · botocore 1.12 | Python 3.3–3.7 | 1.44.23 (Python ≥3.10, 같은 판끼리) |
  | `:9` | google-cloud-storage 1.20.0 | Python 3.5–3.7 | 3.18.1 (Python ≥3.10) |
  | `:10` | django-storages 1.8 | Django 1.11–3.0 | 최신 1.14.6도 Django 5.1까지만 표기 → Django 6에서 되는지는 「추측」 |
  | `:14` | django-redis 5.2.0 | Django 2.2–4.0 | 7.0.0 (`Django>=5.2,<7.0`) |
  | `:15` | django_cache_url 2.0.0 | Python 3.3–3.5 | 3.4.6 (Django 4.2·5.2·6.0) |
- **함께 풀 문제**: P-17 (묶음 E)
- **완료 상태**: Python 3.12 가상환경에서 `requirements.txt` 전체가 깔리고 깨진 의존성이 없다.
- **확인 방법**
  - 새 가상환경에서 `pip install -r requirements.txt` 다음 `pip check` → `No broken requirements found.`
  - Docker 이미지를 빌드한다 (`Dockerfile:60`의 `collectstatic`까지 성공)

## P-17 운영 설정 (저장소 설정이 무시됨, ES5 백엔드)
- **무엇**: 운영 설정이 Django 5.1에서 없어진 설정 이름과 Wagtail 6.0에서 지워진 ES5 백엔드를 쓴다.
- **종류**: 막음 (운영 배포)
- **근거**
  - `bakerydemo/settings/production.py:92` (`STATICFILES_STORAGE`), `:101,110` (`DEFAULT_FILE_STORAGE`)
  - [Django 5.1 노트](https://docs.djangoproject.com/en/stable/releases/5.1/): "The `DEFAULT_FILE_STORAGE` and `STATICFILES_STORAGE` settings is removed." / [django 6.0] `django/conf/global_settings.py`에는 `STORAGES`(274줄)만 있다
  - 옛 이름을 그대로 두면 오류 없이 무시된다는 것은 노트에 없어서 「추측」. 그 결과 whitenoise·S3·GCS가 쓰이지 않는다는 것도 「추측」
  - `bakerydemo/settings/production.py:51,54` (`RequestsHttpConnection`, `elasticsearch5`)
  - [6.0 노트](https://docs.wagtail.org/en/stable/releases/6.0.html): "The Elasticsearch 5 and 6 backends have been removed."
- **함께 풀 문제**: P-16 (묶음 E)
- **완료 상태**: 운영 설정이 `STORAGES`와 지원되는 검색 백엔드를 쓰고, 운영 설정으로 서버가 뜬다.
- **확인 방법**
  - `git grep -nE "STATICFILES_STORAGE|DEFAULT_FILE_STORAGE|elasticsearch5" -- bakerydemo/settings` → 0줄
  - `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`으로 `manage.py check --deploy`를 돌려 오류가 없다

---

## 올리지 않은 줄

gap.md의 줄 가운데 문제로 올리지 않은 것. 왜 뺐는지 한 줄씩 적는다.

| ID | gap.md의 줄 | 뺀 이유 |
|---|---|---|
| U-01 | 1장 django-dotenv (확인 필요) | 판 제약이 없어 막는다는 근거가 없다. 다만 `manage.py:5,9`와 `bakerydemo/wsgi.py:12,16`이 쓰므로 설치 뒤 import는 확인한다 |
| U-02 | 1장 psycopg2 | 지금 범위 `>=2.7,<3.0` 안의 2.9.13이 Python 3.12를 지원해서 막지 않는다 |
| U-03 | 1장 uwsgi (확인 필요) | PyPI에 범위 정보가 없어 막는다는 근거가 없다. 운영 빌드(P-16 확인 방법)에서 드러난다 |
| U-04 | 1장 aws-requests-auth (확인 필요) | 범위 정보가 없고, 막는다는 근거가 없다 |
| U-05 | 1장 끝 Wagtail이 함께 올리는 패키지 (modelcluster·taggit·treebeard·DRF·django-filter·bs4 등) | 우리 파일이 묶지 않아 pip가 함께 올린다. 기능에 미치는 영향은 P-12~P-14의 기준선 비교로 잡힌다 |
| U-06 | 2장 11번 `BASE_URL` → `WAGTAILADMIN_BASE_URL` | 서버는 뜨고 keep.md 기능도 아니다 (관리자 알림 메일의 링크만 빔) |
| U-07 | 3장 메뉴 (낮음) | 자체 위험이 없다. ☰는 저장소 안의 Bootstrap·jQuery다(`templates/base.html:42-43`). 막는 문제(P-04·P-05·P-07)가 풀리면 된다 |
| U-08 | 3장 빵 (낮음) | 평범한 FK 필드와 템플릿 출력이라 따로 깨질 근거가 없다. P-05·P-07에 포함된다 |
| U-09 | 3장 매장 (낮음) | `USE_L10N`이 Django 5.0에서 없어졌지만 지금도 True라 시각 표시가 같다. 영업 상태 판정은 업그레이드와 상관없다 |
| U-10 | 3장 데이터 중 이미지 description 필드 추가 | 새 필드가 생길 뿐 기존 값은 바뀌지 않는다. P-12의 비교에서 "새 필드"로만 나온다 |
| U-11 | 4장 바닥글 아이콘 | keep.md 기능이 아니다. 원인이 P-04와 같아서 P-04를 풀 때 함께 본다 |
| U-12 | 4장 관리자 메뉴 "Bread Categories"·"Bakery Misc" | keep.md 기능이 아니다(편집자 화면). P-08을 풀 때 함께 바뀐다 |
| U-13 | 4장 관리자 아이콘 `fa-*` | keep.md 기능이 아니다. 아이콘 폰트는 6.0에서 지워졌고, `fa-` 이름이 빈칸으로 보이는지는 「추측」 |
| U-14 | 5장 `DEFAULT_AUTO_FIELD` | 위험 없음. `bakerydemo/settings/base.py:91`에 AutoField가 명시돼 있어 Django 6.0 기본값 변경과 상관없다 |
| U-15 | 5장 `@route` | 위험 없음. 8.1에도 있다 (P-13 근거) |
| U-16 | 5장 DB 마이그레이션 사슬 | 위험 없음. 8.1에 wagtailcore 0001~0098이 모두 남아 있다 |
| U-17 | 5장 검색어 데이터 마이그레이션 (`0004_copy_queries`) | keep.md 기능이 아니다(관리자 검색어 통계). 단 하루 집계는 [5.0 노트](https://docs.wagtail.org/en/stable/releases/5.0.html)대로 `copy_daily_hits_from_wagtailsearch` 명령을 따로 돌려야 한다 |
