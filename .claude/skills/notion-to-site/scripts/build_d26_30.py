"""더인 교육 26·28·29·30일차 빌드 (2026-12-14). 노션에 25·27일차 페이지는 없다.
- 노션 커넥터가 이미지를 notion-file-block:// 참조로만 주므로, 사진은 get_file_content(5MB 이하)와
  로그인한 브라우저(5MB 초과)로 받아 <원문 폴더>/<tag>/rawNN.bin 에 두고 make_images.py를 돌린다.
- 제3자 연락처·임시 서버 주소가 적힌 줄은 공개 사이트에 올리지 않는다(prep에서 패턴으로 뺀다).
실행: NOTION_W=<원문 폴더>/ python build_d26_30.py [d26 d28 ...]"""
import sys, re, json
sys.path.insert(0, '.')
import build_d101112 as B
import build_generic as G
import notion2site as N
S = B.S

LINK = re.compile(r'\[((?:(?!\]\().)+?)\]\((https?://[^)\s]+)\)')

def prep_raw(tag):
    path = B.W + f'{tag}_raw.txt'
    s = open(path, encoding='utf-8').read()
    # 노션이 파일 이름을 자동 링크로 만든 것은 글자만 남긴다.
    s = s.replace('[Display.py](http://Display.py)', 'Display.py')
    s = re.sub(r'^강사님 Email .*\n', '', s, flags=re.M)
    s = re.sub(r'^.*trycloudflare\.com.*\n', '', s, flags=re.M)
    # 28일차 첫 번째 Q의 답은 첫 빈 줄까지다(그 뒤 줄은 일반 필기).
    key = '공정이 진행되었을 수도 있다.\n\n<p />\n'
    if key in s and key + '\n<p />' not in s: s = s.replace(key, key + '\n<p />\n')
    open(path, 'w', encoding='utf-8').write(s)

def finish(pid):
    path = N.PROJ + pid + "/index.html"
    page = open(path, encoding="utf-8").read()
    page = LINK.sub(lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>', page)
    open(path, "w", encoding="utf-8").write(page)

C26 = [
 "손그림 — 함수(Fn) 단위를 파이프라인으로 잇기",
 "슬라이드 — 함수 정의(def): 코드의 재사용과 모듈화",
 "슬라이드 — 모듈 Import: NumPy와 Pandas",
 "슬라이드 — np.reshape(): 차원 변경",
 "Slack 학습방 — 텍스트 코드조각으로 코드 공유하기 (다른 사람 이름은 흐리게 처리)",
 "슬라이드 — 클래스 불균형이 학습에 미치는 영향 (역빈도 가중치)",
 "예제 10 — 웨이퍼 맵 회전·뒤집기 증강",
 "슬라이드 — Pandas·pkl 단원의 학습 목표",
 "슬라이드 — pickle(pkl) 파일",
 "Kaggle 첫 화면",
 "Hugging Face 첫 화면",
 "LSWMD.pkl의 failureType 개수 확인 (라벨이 없는 7889개는 학습에서 제외)",
 "슬라이드 — KNN의 fit()과 predict()",
 "실습 — KNN 학습·평가 결과 (Accuracy 0.99)",
 "실습 코드 — 라벨 정리 함수 normalize_label()",
 "실습 코드 — train_test_split()",
 "실습 코드 — KNN 학습·예측·정확도",
 "실습 — 좌표 4개에 라벨을 주고 k=1로 예측",
 "손그림 — 네 칸에 대각선으로 놓인 ○와 □ (직선으로 나눌 수 없는 XOR)",
 "슬라이드 — 혼동 행렬(Confusion Matrix) 읽기",
 "손그림 — 대각선 위의 값",
 "슬라이드 — 학습/테스트 데이터 분리 (stratify)",
 "슬라이드 — RandomForest 학습 실행",
 "슬라이드 — KNN·SVM·RandomForest 모델 생성 코드",
 "실습 결과 — KNN·SVM·RF의 정확도와 혼동 행렬",
]
C28 = [
 "손그림 — ADI CD와 ACI CD의 차이 (Etch Bias)",
 "교재 — Yield의 단계별 구분과 Cumulative Yield",
 "교재 — Defect in Semiconductor (Parametric · Systematic · Hard Defect)",
 "교재 — Target Yield and Process (공정 정밀도와 정확도)",
 "손그림 — 시간에 따른 Yield 변화 (파란색: 올라간 지점, 빨간색: 떨어진 지점)",
 "손그림 — 분포가 좁아지는 모습 (Process Precision)",
 "손그림 — Wafer Center와 Edge의 Contact 형상과 저항 식",
 "손그림 — 시간에 따른 Yield 곡선과 더 빠른 수율 향상",
 "강의 화면 — Sample Wafer Map (Composite Map)",
 "손그림 — Line Edge Roughness(LER)와 Line Width Roughness(LWR)",
 "교재 — Edge Placement Error의 구성",
 "교재 — Edge Placement Error 설명",
 "손그림 — Half pitch와 LELELE · LE",
 "교재 — Principle of SEM (입사 전자에서 나오는 신호)",
 "그림 — SE(비탄성 산란)와 BSE(탄성 산란)",
 "교재 — 주사전자현미경과 광학현미경 비교",
 "교재 — SEM Structure (SE · BSE · EDX)",
 "교재 — Electron Beam for Analysis (신호별 발생 깊이)",
 "교재 — Electron Beam for Analysis (SE · AE · BSE · X-ray)",
 "교재 — In Line SEM Image (SE line profile)",
 "교재 — SEM Image (ONO 막 두께 측정)",
 "교재 — SEM Image (Hole의 SE · BSE 이미지와 line profile)",
]
C29 = [
 "VS Code — 작업 폴더의 터미널과 Python 버전 확인",
 "VS Code Explorer — New File",
 "VS Code Explorer — .venv 폴더 경로",
 "Windows PowerShell 창",
 "PowerShell — 상위 폴더를 거쳐 works 폴더로 이동",
 "PowerShell — ls로 폴더 확인 후 cd Works",
 "VS Code 터미널 — pip install torch",
 "슬라이드 — 실전 CNN 예시 (SimpleCNN)",
 "그림 — Flattening과 Fully-connected layers",
 "슬라이드 — Fully Connected Layer (전결합층)",
 "슬라이드 — Convolution: 합성곱 연산의 기초",
 "슬라이드 — Stride: 필터 이동 간격",
 "슬라이드 — Padding: 가장자리 정보 보존",
 "슬라이드 — nn.MaxPool2d(): 크기 축소와 특징 강조",
 "슬라이드 — Shape 변화 추적: 층별 크기 변환",
 "슬라이드 — 웨이퍼 결함 탐지 실습 준비사항",
 "그림 — MNIST 분류용 CNN 구조",
 "슬라이드 — 실습: MNIST용 CNN 모델 작성",
 "슬라이드 — Shape 변화 추적하기 (forward에 print 넣기)",
 "슬라이드 — Pickle 파일의 이해",
 "슬라이드 — WM-811K 클래스 분포 예시",
 "슬라이드 — 이미지 shape 분포 확인과 크기 통일",
]
C30 = [
 "슬라이드 — 이 단원에서 배울 내용 (CNN)",
 "슬라이드 — 특징 추출의 계층적 구조",
 "웹 프로그램 화면 — 클래스별 점수",
 "슬라이드 — Conv → ReLU → Pool 반복 구조",
 "슬라이드 — 주요 PyTorch 모듈",
 "웹 프로그램 화면 — Grad-CAM 비교 (1ch · 2ch)",
 "슬라이드 — WaferCNN 클래스 구현",
 "그림 — CNN의 전체 구조 (Feature Extraction · Classification)",
 "그림 — Max Pooling (2×2, Stride 2)",
 "슬라이드 — 연산량 감소 효과",
 "슬라이드 — Flatten 단독 실행 예시",
 "AI 대화 캡처 — Flatten이 하는 일",
 "슬라이드 — 역전파(Backpropagation)",
 "AI 대화 캡처 — 역전파를 하는 이유",
 "Git 설치 페이지 (Windows)",
]

PAGES = {
 'd26': dict(pid='thein-day26', title='더인 교육 26일차', side='26일차', date='2026-12-08', cap=C26,
   H2=["함수 정의(def): 코드의 재사용과 모듈화", "오후", "데이터 증강", "Pandas와 pkl", "KNN(k-Nearest Neighbors)",
       "KNN 군집", "sklearn SVM", "혼돈 행렬 → 중요한 개념이고, 프로젝트 때 많이 나올 예정",
       "선형과 비선형을 바꿔가며 진행해봐라", "Random Forest", "261208 팀프로젝트 회의"],
   H3=[], INS=[], first='들어가며 (프로젝트)', drop=('<b>들어가며 (프로젝트)</b>',),
   desc='더인 교육 26일차: 웨이퍼 결함 분류 프로젝트 안내, 함수와 모듈, NumPy·Pandas·pkl, 데이터 증강, KNN·SVM·혼동 행렬·Random Forest'),
 'd28': dict(pid='thein-day28', title='더인 교육 28일차', side='28일차', date='2026-12-10', cap=C28,
   H2=["Yield", "전체적인 Yield flow가 어떻게 되는지", "Yield 관점에서의 defect이란?", "Target Yield and Process",
       "PCB에 대한 얘기", "점심 이후", "Risk Management", "Inspection"],
   H3=["인싸이트", "Inspector - Bright/Dark Field", "Inspection process", "Gauge R&R"],
   INS=[], first='Purpose of MI', drop=('<b>들어가며</b>', '<b>Purpose of MI</b>'),
   cm={"001c69f5a2a4": ["이 부분 이해 못하긴 했어"], "001c1686af35": ["이런거 선뜻 설명을 못한다 내가."]},
   desc='더인 교육 28일차: MI와 COPQ, Yield와 Defect, Target Yield, Wafer map, Edge Placement Error·EUV 확률 결함, SEM, Inspection, Gauge R&R'),
 'd29': dict(pid='thein-day29', title='더인 교육 29일차', side='29일차', date='2026-12-11', cap=C29,
   H2=["인공 신경망", "ReLU(렐루) 활성화 함수", "손실 함수의 종류와 활용", "역전파", "웨이퍼 결함 패턴의 특징",
       "VS code 에서 Terminal 관리하는 방법", "Terminal 에서 쳐서 다운로드", "프로젝트", "waferMap의 CNN에 대한 얘기",
       "MLP와 CNN에 대한 이해", "데이터셋(Dataset)", "CNN", "Kaggle 데이터 실습"],
   H3=["규린 IDEA", "서진 누나 IDEA", "인혁 형님 IDEA"],
   INS=[("규린 IDEA", "h2", "팀 아이디어")], first='들어가며', drop=('<b>들어가며</b>',),
   desc='더인 교육 29일차: 인공 신경망·ReLU·손실 함수·역전파, VS Code 터미널, CNN(Convolution·Stride·Padding·Pooling), Kaggle 데이터 실습'),
 'd30': dict(pid='thein-day30', title='더인 교육 30일차', side='30일차', date='2026-12-15', cap=C30,
   H2=["점심 이후", "기타 (강사님이 제안한 내용)"], H3=[],
   INS=[("@IMG1", "h2", "CNN 구조와 레이어"), ("@IMG11", "h2", "Flatten과 역전파")],
   first='들어가며', drop=('<b>들어가며</b>',),
   desc='더인 교육 30일차: CNN의 Conv·ReLU·Pool 구조, PyTorch 모듈, WaferCNN, Flatten과 역전파, Git과 GitHub'),
}

if __name__ == '__main__':
    for tag in (sys.argv[1:] or PAGES):
        p = PAGES[tag]
        prep_raw(tag)
        cap = {i + 1: c for i, c in enumerate(p['cap'])}
        G.build_page(tag, p['pid'], p['title'], p['side'], p['date'], '교육', p.get('cm', {}), cap,
                     S(p['H2']), S(p['H3']), p['INS'], p['first'], p['drop'], p['desc'])
        finish(p['pid'])
