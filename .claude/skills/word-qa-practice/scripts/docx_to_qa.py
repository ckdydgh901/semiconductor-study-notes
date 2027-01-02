"""Word(.docx) 'Q1. … / A1. …' 정리노트 -> 사이트 "Q&A" 영역의 분류별 연습 페이지(topics/qa-*/index.html).
질문만 보이고 클릭하면 답이 펼쳐지는 <details> 카드로 만든다. file://에서 동작(서버·fetch 불필요).

사용: python docx_to_qa.py <docx경로> [<작업폴더>]
  - Word가 열려 있어도 읽을 수 있지만, 저장하지 않은 수정은 파일에 없다(Ctrl+S 후 실행).
  - 열린 Word 파일은 작업폴더로 복사해서 읽는다(원본은 건드리지 않음).
규칙(원문 그대로): 질문/답 텍스트·번호·오타·메모(*…, (수정이 필요한 답변) 등)를 바꾸지 않는다.
  "[답변]" 줄(구분 표시)만 뺀다.
분류(CATEGORIES)는 질문 번호 기준으로 이 파일에서 정한다. 분류에 없는 질문이 있으면 아무것도 쓰지 않고 멈춘다.
분류 페이지는 통째로 다시 만들어지므로, 페이지에만 직접 추가한 문항은 EXTRA나 Word에 옮겨 두어야 남는다.
"""
import sys, os, re, html, shutil, tempfile
import docx

PROJ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")).replace("\\", "/")

# (폴더 id, 분류 이름, [(소제목, [질문 번호…]), …]). 순서는 topics.js의 하위 탭 순서와 같다.
CATEGORIES = [
    ("qa-basic", "반도체 기초와 소자", [
        ("반도체의 정의와 종류", ["1", "2"]),
        ("건물 비유, 공정 변천사", ["4", "5"]),
        ("유전체와 High-k / Low-k", ["6", "6-1", "7", "7-1", "7-2", "8"]),
        ("8대 공정", ["9"]),
        ("Wafer", ["24", "25", "25-1"]),
        ("소자", ["32"])]),
    ("qa-photo", "Photo", [
        ("Photo 공정 기초", ["10", "11", "12", "15"]),
        ("해상도, Yellow Room, 스넬의 법칙·간섭·회절", ["16", "17", "18", "19", "20"]),
        ("PR", ["21", "22", "23", "23-1", "23-2", "23-3"]),
        ("NA, k₁, 회로 선폭", ["26", "27", "27-1", "28"]),
        ("Bake, PEB, HMDS, Adhesion", ["29", "30", "31", "31-1", "31-2", "31-3"])]),
    ("qa-etch", "Etch", [("Dry Etch와 Wet 공정", ["13", "14"])]),
    ("qa-oxidation", "Oxidation", [("SiO₂", ["31-4", "33"])]),
    ("qa-diffusion", "Diffusion", []),
    ("qa-implant", "Ion Implantation", []),
    ("qa-depo", "Deposition", [("Nitride와 Passivation", ["3", "3-1", "33-1"])]),
    ("qa-metal", "Metal", []),
    ("qa-cmp", "CMP", []),
    ("qa-clean", "Clean", []),
    ("qa-equip", "장비", []),
    ("qa-ai", "AI·데이터 분석", []),
]

Q_RE = re.compile(r"^(?:\[[^\]]*\]\s*)?Q(\d+(?:-\d+)?)[.)]")


# 사용자가 승인한 첨자·단위 표기 수정(2026-11-08 "전부 적용"). 재변환해도 유지되도록 출력 단계에서 적용한다.
# 새 표기 후보가 생기면 사용자에게 먼저 묻고 승인된 것만 여기에 추가한다. Vt, Vth 같은 관용 표기는 넣지 않는다.
NOTATION = [
    (r"SiO2", "SiO₂"),
    (r"Si3N4", "Si₃N₄"),
    (r"(?<=\d)um(?![A-Za-z])", "μm"),
    (r"(?<![A-Za-z])k1(?![0-9])", "k₁"),
    (r"10\^-3", "10⁻³"),
    (r"10\^3", "10³"),
    (r"(?<![\d.])(\d+)도(?=(?:\(특정 고온\)|가 넘))", r"\1°C"),  # 온도 "130도" → 130°C (각도 90도는 건드리지 않음)
    (r"Novarac", "Novolac"),  # 철자 수정(2026-12-01 사용자 승인)
]


def fix_notation(s):
    for pat, rep in NOTATION:
        s = re.sub(pat, rep, s)
    return s


def esc(s):
    return html.escape(fix_notation(s), quote=False)


def parse(path):
    d = docx.Document(path)
    paras = [p.text.replace("\r", "").strip() for p in d.paragraphs]
    head, items, cur = [], [], None
    for t in paras:
        m = Q_RE.match(t)
        if m:
            cur = {"id": m.group(1), "q": t, "qsub": [], "ans": [], "marker": False}
            items.append(cur)
            continue
        if not t:
            continue
        if cur is None:
            head.append(t)
        elif t == "[답변]":
            cur["marker"] = True
        elif not cur["marker"] and not re.match(r"^A[\d-]*[.)]", t) and not cur["ans"]:
            cur["qsub"].append(t)          # 질문 아래 보기/키워드(예: Q1의 1.~3.)
        else:
            cur["ans"].append(t)
    return head, items


# Word 원본에는 없고 사용자가 사이트에 직접 추가해 달라고 한 답변(문항 번호별). 다시 변환해도 유지된다.
EXTRA = {
    "1": ["Ref) 다른 관점에서의 답변",
          "반도체는 도체와 부도체의 중간 성질을 가지며, 불순물 도핑이나 외부 자극(전기, 빛, 열)으로 전기전도도를 조절할 수 있는 물질입니다."],
}


def card(it):
    qsub = "".join('<span class="qsub">%s</span>' % esc(x) for x in it["qsub"])
    ans = "".join("<p>%s</p>" % esc(x) for x in it["ans"]) or "<p>(답변 없음)</p>"
    ans += "".join("<p>%s</p>" % esc(x) for x in EXTRA.get(it["id"], []))
    return ('      <details class="note qa qa-card" id="q%s"><summary><b>[질문 노트]</b><span class="q">%s</span>%s</summary>\n'
            '        <div class="ans">%s</div>\n      </details>\n') % (it["id"], esc(it["q"]), qsub, ans)


def tips_html(head):
    tips = head[1:]  # head[0]은 문서 제목
    if not tips:
        return ""
    return ('    <div class="note"><b>[사용자 노트 필기]</b>\n' +
            "".join("      <p>%s</p>\n" % esc(x) for x in tips) + "    </div>\n")


def renumber(card_html, n):
    """화면에 보이는 번호만 분류 안 순서(1, 2, 3…)로 바꾼다. id(#q3-1 등)는 Word 번호 그대로 둔다."""
    out, q = re.subn(r'(<span class="q">(?:\[[^\]]*\]\s*)?Q)\d+(?:-\d+)?', r'\g<1>%d' % n, card_html, count=1)
    assert q == 1, card_html[:120]
    return re.sub(r'<p>A(?:\d+(?:-\d+)?)?(?=[.)])', '<p>A%d' % n, out)


def build(pid, name, groups, cards, tips):
    """cards: {질문 번호: <details> HTML}"""
    body, count = [], 0
    for n, (sub, ids) in enumerate(groups, 1):
        body.append('    <section>\n      <h2 id="s%d">%d. %s</h2>\n' % (n, n, sub))
        for i in ids:
            count += 1
            body.append(renumber(cards[i], count))
        body.append("    </section>\n\n")
    if not count:
        body.append('    <p class="meta">아직 문항이 없습니다.</p>\n')
    return '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>질문 노트 %(title)s</title>
<meta name="description" content="%(title)s 질문과 답변. 질문만 보고 답해 본 뒤 눌러서 답을 확인하는 연습용 페이지">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/style.css">
</head>
<body data-root="../../" data-topic="%(pid)s">

<div id="progress" aria-hidden="true"></div>

<header class="site-header">
  <button id="menuBtn" class="icon-btn menu-btn" aria-label="목차 열기" aria-expanded="false">☰</button>
  <a id="brand" class="brand" href="../../index.html">나의 공부 공간</a>
  <nav id="tabs" class="tabs" aria-label="주제"></nav>
  <button id="themeBtn" class="icon-btn" aria-label="다크 모드 전환">◐</button>
</header>

<div class="layout">
  <aside id="sidebar" class="sidebar" aria-label="목차">
    <div class="sidebar-head">
      <a href="#top" class="sidebar-title">%(title)s</a>
    </div>
    <nav id="toc"></nav>
  </aside>
  <div id="scrim" class="scrim"></div>

  <main id="top" class="content">

    <header class="cover">
      <h1>질문 노트: %(title)s</h1>
      <p class="meta">질문만 보고 먼저 말해 본 뒤, 질문을 눌러서 답변을 확인합니다. (%(count)d문항)</p>
      <p class="meta">출처: Word 파일 「반도체 정리노트」 (사용자 정리)</p>
      <div class="qa-tools">
        <button type="button" class="qa-btn" id="openAll">모두 펼치기</button>
        <button type="button" class="qa-btn" id="closeAll">모두 접기</button>
      </div>
    </header>

%(tips)s
%(body)s
    <footer class="site-footer">
      <p>질문과 답변은 사용자가 Word에 정리한 원문 그대로입니다.</p>
      <p><span id="updatedAt"></span> · <a href="../../index.html">홈으로</a></p>
    </footer>
  </main>
</div>

<button id="toTop" class="to-top" aria-label="맨 위로" hidden>↑</button>

<div id="lightbox" class="lightbox" hidden role="dialog" aria-modal="true" aria-label="이미지 확대">
  <button class="lb-close" aria-label="닫기">✕</button>
  <img alt="">
  <p class="lb-cap"></p>
</div>

<script src="../../topics.js"></script>
<script src="../../assets/common.js"></script>
<script src="../../assets/topic.js"></script>
<script src="../../assets/qa.js"></script>
<script>
(function () {
  var all = function () { return document.querySelectorAll('details.qa-card'); };
  var set = function (v) { Array.prototype.forEach.call(all(), function (d) { d.open = v; }); };
  document.getElementById('openAll').addEventListener('click', function () { set(true); });
  document.getElementById('closeAll').addEventListener('click', function () { set(false); });
  /* 주소의 #q31 처럼 질문으로 바로 이동하면 그 질문은 펼쳐 둔다 */
  function openHash() { var h = location.hash; if (h.indexOf('#q') === 0) { var e = document.getElementById(h.slice(1)); if (e && e.tagName === 'DETAILS') e.open = true; } }
  openHash(); window.addEventListener('hashchange', openHash);
})();
</script>
</body>
</html>
''' % dict(title=name, pid=pid, count=count, tips=tips, body="".join(body))


def write_pages(cards, tips):
    used = [i for _, _, g in CATEGORIES for _, ids in g for i in ids]
    unmapped = [i for i in cards if i not in used]
    missing = [i for i in used if i not in cards]
    if unmapped or missing or len(used) != len(set(used)):
        sys.exit("CATEGORIES를 고치세요. 분류 없는 질문: %s / 없는 번호: %s" % (unmapped, missing))
    for pid, name, groups in CATEGORIES:
        out_dir = os.path.join(PROJ, "topics", pid)
        os.makedirs(out_dir, exist_ok=True)
        open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(build(pid, name, groups, cards, tips))
        print(pid, sum(len(ids) for _, ids in groups))


if __name__ == "__main__":
    src = sys.argv[1]
    work = sys.argv[2] if len(sys.argv) > 2 else tempfile.gettempdir()
    tmp = os.path.join(work, "_qa_copy.docx")
    shutil.copy(src, tmp)                      # Word가 열어 둔 파일이어도 복사본으로 읽는다
    head, items = parse(tmp)
    write_pages({it["id"]: card(it) for it in items}, tips_html(head))
    print("questions:", len(items))
    print("empty answers:", [it["id"] for it in items if not it["ans"]])
    print("with qsub:", [it["id"] for it in items if it["qsub"]])
