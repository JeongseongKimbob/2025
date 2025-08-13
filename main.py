# app.py
import streamlit as st
import pandas as pd
import random
import json
import io
from datetime import datetime

# =====================
# 🌟 기본 설정
# =====================
st.set_page_config(
    page_title="영어 수행평가 메이커 ✨",
    page_icon="📚",
    layout="wide"
)

# 전역 이모지 스위치
if "use_emoji" not in st.session_state:
    st.session_state.use_emoji = True

# 난수 고정용 시드
def seed_from(*args):
    s = "|".join(map(str, args))
    random.seed(s)

# =====================
# 📦 데이터 뱅크
# =====================
CEFR_MAP = {
    "초급(A2)": {"range": (1,2), "desc": "짧은 문장, 기본 어휘 중심"},
    "중급(B1)": {"range": (2,3), "desc": "단락 구성, 설명·의견 제시"},
    "상급(B2)": {"range": (3,4), "desc": "논증·비교·반론 포함"},
}

TOPIC_BANK = {
    "문화": [
        "K-pop의 글로벌 인기 요인",
        "지역 축제 비교: 집단 정체성과 참여",
        "교복 문화의 장단점",
    ],
    "과학": [
        "수면과 학습 기억 💭",
        "백신과 집단면역",
        "재생에너지와 학교 탄소발자국 🌱",
    ],
    "사회": [
        "디지털 시민성과 댓글 문화",
        "봉사활동이 진로 선택에 미치는 영향",
        "AI 윤리와 공정성 🤖⚖️",
    ],
    "건강": [
        "설탕 섭취와 건강 습관",
        "운동 루틴 만들기",
        "수행평가 스트레스 관리 🧘",
    ],
    "환경": [
        "제로웨이스트 실천 계획",
        "미세플라스틱과 소비 패턴",
        "교내 분리수거 캠페인 ♻️",
    ],
    "예술": [
        "공연 감상문: 메시지와 연출",
        "뮤지컬과 영화의 스토리텔링 비교",
        "가사 속 은유 해석 🎭",
    ],
    "기술": [
        "스마트폰이 주의집중에 미치는 영향",
        "자율주행과 도시의 변화",
        "생성형 AI로 바뀌는 학습법 💡",
    ],
    "윤리": [
        "확률 기반 의사결정의 공리주의적 쟁점",
        "표절·인용·재구성의 경계",
        "SNS에서의 사실 확인 문화 🧐",
    ],
    "경제": [
        "용돈 예산·기회비용 설계",
        "가격 탄력성과 소비 습관",
        "인플레이션 뉴스 읽기 💵",
    ],
}

# 진로(커리어) 연계 주제 뱅크
CAREER_TOPIC_BANK = {
    "공학·컴퓨터": [
        "자율주행 윤리와 안전 기준 🤖🚗",
        "오픈소스 라이선스와 학습 자료 인용",
        "앱 접근성(Accessibility) 체크리스트 만들기",
    ],
    "의약·보건": [
        "백신 망설임과 공중보건 커뮤니케이션",
        "수면 위생과 학업 성취 상관성",
        "영양 라벨 읽기와 건강 선택 🥗",
    ],
    "경영·경제": [
        "구독경제의 장단점과 소비자 후생",
        "인플레이션 뉴스 읽기와 생활물가",
        "광고 설득 전략과 윤리 💼",
    ],
    "법·정치": [
        "가짜뉴스와 표현의 자유의 경계",
        "청소년 정책 제안문 쓰기",
        "저작권·공정이용과 학습자료 인용 ⚖️",
    ],
    "교육": [
        "AI 튜터의 장단점과 공정성",
        "협력학습이 학습동기에 미치는 영향",
        "학교 독서 문화 활성화 캠페인 📚",
    ],
    "예술·디자인": [
        "뮤지컬과 영화의 스토리텔링 비교 🎭",
        "AI 생성이미지와 저작권",
        "전시 포스터 카피라이팅 만들기",
    ],
    "사회과학": [
        "디지털 시민성·댓글 문화 분석",
        "청소년 자원봉사와 사회적 자본",
        "설문 설계와 응답 편향 🧪",
    ],
    "환경·지속가능": [
        "교내 탄소발자국 줄이기 계획",
        "플라스틱 대체재의 실효성",
        "제로웨이스트 실천 보고서 ♻️",
    ],
    "미디어·저널리즘": [
        "헤드라인 프레이밍 비교 분석",
        "사실 확인(팩트체크) 루틴 만들기",
        "인터뷰 기사 작성과 출처 관리 📰",
    ],
    "체육·스포츠": [
        "스포츠맨십과 페어플레이 스피치",
        "드럭-프리 캠페인 제안",
        "수면·영양이 경기력에 미치는 영향 🏃",
    ],
    "데이터과학·AI": [
        "데이터 편향과 공정성",
        "프롬프트 엔지니어링과 책임 있는 사용",
        "시각화 윤리와 오해의 소지 차트 📊",
    ],
    "국제관계": [
        "문화 간 커뮤니케이션의 오해와 해결",
        "글로벌 이슈 기사 비교 읽기",
        "국제 기구의 역할 소개 🌍",
    ],
}

SCAFFOLDS = {
    "Opinion": ["In my opinion, ~", "I believe that ~ because ~", "From my perspective, ~"],
    "Compare/Contrast": ["Compared to ~, ~", "However, unlike ~, ~", "Both A and B ~ but ~"],
    "Cause-Effect": ["Because of ~, ~", "This leads to ~", "As a result, ~"],
    "Presentation": ["Today, I'd like to talk about ~", "First, ~ Second, ~ Finally, ~", "Thank you for listening."],
}

FEEDBACK_BANK = {
    "강점": [
        "Clear main idea and logical flow 👏",
        "Good use of examples and details ✨",
        "Pronunciation was clear and confident 🎤",
        "Appropriate vocabulary for the task 👍",
        "Credible sources cited correctly 🔗",
    ],
    "개선": [
        "Add more supporting evidence 🔎",
        "Vary sentence structures for fluency 🧩",
        "Check subject–verb agreement ✅",
        "Use transitions between paragraphs ↔️",
        "명확한 인용(저자·연도·URL) 추가 📎",
        "신뢰도 낮은 출처(블로그·위키 무단 인용) 지양 🚫",
    ],
    "다음 단계": [
        "Practice with a 2-minute timer ⏱️",
        "Create a vocabulary list and review 📒",
        "Record and self-evaluate your speaking 🔁",
        "Exchange peer feedback using the rubric 🤝",
        "교사와 출처 신뢰도(저자·기관·최근성) 점검 👀",
    ]
}

RUBRIC_CRITERIA = {
    "공통": ["내용의 충실성", "조직과 일관성", "어휘·문법의 적절성", "출처의 신뢰성·표기 정확성"],
    "말하기": ["발음·억양", "시간 준수·자신감"],
    "쓰기": ["맞춤법·구두법", "형식 준수"],
}

# 점수 서술자
def descriptor(level:str, band:int):
    base = {
        4: "탁월: 주제에 대한 깊이 있는 통찰과 정확한 언어 사용",
        3: "우수: 명료한 주장과 적절한 근거, 약간의 오류",
        2: "보통: 기본 요구 충족, 제한적 전개와 간헐적 오류",
        1: "기초: 아이디어가 단편적이며 언어 오류가 이해에 영향",
    }
    if level.startswith("초급") and band==2:
        return "보통: 단문 위주 전개, 의미 전달은 가능"
    if level.startswith("초급") and band==1:
        return "기초: 기본 어휘 중심, 모범문장 활용 필요"
    if level.startswith("상급") and band==3:
        return "우수: 반론·비교 포함, 간헐적 복잡구문 오류"
    return base[band]

# =====================
# 🧠 생성 로직
# =====================
def pick_topic(categories, level, career=None):
    cats = categories or list(TOPIC_BANK.keys())
    pool = []
    for c in cats:
        pool += TOPIC_BANK.get(c, [])
    if career and career in CAREER_TOPIC_BANK:
        pool += CAREER_TOPIC_BANK[career]
    if not pool:
        pool = sum(TOPIC_BANK.values(), [])
    return random.choice(pool)

def make_prompt(task_type:str, level:str, topic:str, time_min:int, length:str, min_sources:int = 2):
    emoji = "" if not st.session_state.use_emoji else {
        "말하기": "🎤",
        "쓰기": "✍️",
        "읽기": "📖",
        "듣기": "🎧",
        "프로젝트": "🧩",
    }.get(task_type, "📝")

    level_note = CEFR_MAP[level]["desc"]

    base = f"**{emoji} 수행과제 ({task_type}) — 주제: {topic}**\n\n"
    base += f"난이도: {level} · 가이드: {level_note} · 권장 시간: {time_min}분 · 분량: {length} · 최소 출처: {min_sources}개\n\n"

    if task_type == "말하기":
        steps = [
            "Hook로 1문장 관심 끌기",
            "주장 또는 핵심 아이디어 제시",
            "근거 2개와 예시 제시(각 근거에 출처 1개 이상)",
            "요약 및 청중 질문 1개 던지기",
        ]
    elif task_type == "쓰기":
        steps = [
            "주제문(topic sentence) 제시",
            "근거·예시 2~3문장 전개(출처 2개 이상)",
            "반론 또는 비교 1문장 추가(출처 인용 가능)",
            "마무리 문장(시사점) 작성",
        ]
    elif task_type == "읽기":
        steps = [
            "텍스트 핵심어 5개 표시",
            "중심 내용 2문장 요약",
            "작성자의 의도·어조 파악",
            "비판적 질문 1개 만들기(추가 자료 1개 찾아 인용)",
        ]
    elif task_type == "듣기":
        steps = [
            "키워드 청취 기록(5개)",
            "주제·세부사항 정리",
            "화자의 목적·태도 파악",
            "관련 자료 1개 찾아 근거 보강(출처 표기)",
        ]
    else:  # 프로젝트
        steps = [
            "소주제 정하고 역할 분담",
            "자료 조사와 출처 관리",
            "산출물 제작(포스터/영상/보고서)",
            "발표 및 동료평가 진행",
        ]

    diff = {
        "기본": "문장 틀 제공 + 핵심 어휘 목록 사용",
        "도전": "문장 다양화(부사절/관계절) + 연결어 사용",
        "확장": "반론 제시·데이터 인용·시사점 제시",
    }

    citation = (
        f"**📎 출처 표기 지침**\n"
        f"- 최소 {min_sources}개 신뢰할 수 있는 출처 인용(공공기관·학술·교과서·주요 언론 등)\n"
        f"- 본문 내 인용 예: (Author, Year) 또는 [기관명, 연도]\n"
        f"- 참고문헌 예: Author. (Year). *Title*. Publisher/Website. URL\n"
        f"- 체크리스트: 저자/기관 · 제목 · 연도 · URL · 열람일\n\n"
    )

    lines = [f"- {i+1}. {s}" for i, s in enumerate(steps)]
    prompt = (
        base
        + "\n".join(lines)
        + "\n\n**난이도별 가이드**\n"
        + "\n".join([f"- {k}: {v}" for k, v in diff.items()])
        + "\n\n"
        + citation
    )
    return prompt

def make_scaffold(level:str):
    if level.startswith("초급"):
        hints = [
            "문장 길이를 10~12단어로 제한",
            "SVO 기본 구조 유지",
            "Opinion/Reason/Example/Conclusion 틀 사용",
        ]
    elif level.startswith("중급"):
        hints = [
            "연결어 (However, Therefore, In addition) 활용",
            "비교·대비 문장 1회 이상",
            "예시와 설명의 균형 유지",
        ]
    else:
        hints = [
            "반론 제기 후 재반박 1회",
            "데이터·출처 1개 인용",
            "수사적 질문·메타평 사용",
        ]
    return hints

# =====================
# 🧮 100점 만점 루브릭 (실점 입력/합산)
# =====================
def make_rubric(task_type:str, level:str):
    crit = RUBRIC_CRITERIA["공통"].copy()
    if task_type == "말하기":
        crit += RUBRIC_CRITERIA["말하기"]
    if task_type == "쓰기":
        crit += RUBRIC_CRITERIA["쓰기"]

    # 각 항목별 배점 (총합 100점)
    total_points = 100
    points_per_crit = total_points // len(crit)
    remainder = total_points - points_per_crit * len(crit)  # 분배 후 남는 점수(있으면 첫 항목에 더함)

    rows = []
    scores = {}
    total_score = 0

    for idx, c in enumerate(crit):
        max_pts = points_per_crit + (1 if idx == 0 and remainder > 0 else 0)
        desc = {
            4: descriptor(level,4),
            3: descriptor(level,3),
            2: descriptor(level,2),
            1: descriptor(level,1)
        }
        score = st.number_input(
            f"🧾 {c} 점수 (0~{max_pts})",
            min_value=0, max_value=max_pts, step=1, value=0, key=f"score_{c}"
        )
        scores[c] = {"만점": max_pts, "점수": score}
        total_score += score
        rows.append({
            "평가 요소": c,
            "만점": max_pts,
            "점수": score,
            "4점 설명": desc[4],
            "3점 설명": desc[3],
            "2점 설명": desc[2],
            "1점 설명": desc[1]
        })

    df = pd.DataFrame(rows)
    st.success(f"🎯 총점: **{total_score} / {total_points}점**")
    return df, scores, total_score, total_points

def feedback_suggestions():
    return FEEDBACK_BANK

# =====================
# 🎛️ 사이드바: 설정
# =====================
with st.sidebar:
    st.markdown("# 📚 영어 수행평가 메이커")
    st.toggle("이모지 활성화 😎", key="use_emoji", value=st.session_state.use_emoji)
    st.divider()

    colA, colB = st.columns(2)
    with colA:
        school = st.text_input("학교", placeholder="금호고등학교")
        grade = st.selectbox("학년", ["1학년","2학년","3학년"], index=2)
        klass = st.text_input("반", placeholder="3반")
    with colB:
        teacher = st.text_input("교사명", placeholder="영어과 ○○선생님")
        date_str = st.date_input("평가 일자", value=datetime.today())

    st.markdown("### 🧑‍🎓 학생 설정")
    student = st.text_input("이름", placeholder="홍길동")
    level = st.selectbox("수준(CEFR)", list(CEFR_MAP.keys()), index=1)
    career = st.selectbox(
        "진로(커리어)",
        ["(선택 안 함)","공학·컴퓨터","의약·보건","경영·경제","법·정치","교육",
         "예술·디자인","사회과학","환경·지속가능","미디어·저널리즘","체육·스포츠",
         "데이터과학·AI","국제관계"],
        index=0
    )
    strengths = st.multiselect("강점", ["발표 자신감","어휘력","조직력","발음","문법 정확성"])
    needs = st.multiselect("보완점", ["아이디어 전개","근거 제시","문장 다양화","발음","인용·출처"])

    st.markdown("### 🧩 과제 설정")
    task_type = st.selectbox("유형", ["말하기","쓰기","읽기","듣기","프로젝트"], index=1)
    categories = st.multiselect("소재", list(TOPIC_BANK.keys()), default=["사회","기술"])
    time_min = st.slider("권장 시간(분)", 3, 30, 8)
    length = st.selectbox("분량 가이드", ["문장 6~8","문장 10~12","단락 2~3","발표 1~2분","발표 2~3분"], index=2)
    min_sources = st.slider("필수 출처 개수", 1, 5, 2)

    make_btn = st.button("✨ 과제 생성하기", type="primary")

# =====================
# 🧾 본문: 탭 UI
# =====================
TAB1, TAB2, TAB3, TAB4, TAB5 = st.tabs([
    "📝 과제 생성", "📏 루브릭(100점)", "🧡 피드백", "🧰 자료·발문", "👥 배치(여러 명)"
])

if make_btn:
    seed_from(student, level, task_type, tuple(categories), time_min, length, career, min_sources)
    topic = pick_topic(categories, level, None if career == "(선택 안 함)" else career)
    prompt = make_prompt(task_type, level, topic, time_min, length, min_sources)
    scaffold = make_scaffold(level)

    with TAB1:
        st.markdown(f"## {student or '학생'}을 위한 맞춤 과제")
        info = f"학교: {school} · {grade} {klass} · 담당: {teacher} · 일자: {date_str}"
        st.caption(info)
        st.markdown(prompt)

        # 내보내기(전체)
        export_md = f"""
### 📚 영어 수행과제 — {student or '학생'}
- 학교/학급: {school} / {grade} {klass}
- 담당교사: {teacher}
- 일자: {date_str}
- 유형: {task_type}
- 수준: {level}
- 진로: {career}

{prompt}

#### 🔧 스캐폴드(레벨별 힌트)
- """ + "\n- ".join(scaffold) + "\n\n" + \
"""#### 📚 참고문헌(References)
""" + "\n".join([f"- [ ] Author. (Year). *Title*. Publisher/Website. URL (accessed {datetime.today().date()})" for _ in range(min_sources)])

        st.download_button(
            "⬇️ 과제 Markdown 저장",
            data=export_md,
            mime="text/markdown",
            file_name=f"{student or 'student'}_{task_type}_task.md"
        )

    with TAB2:
        st.markdown("## 📏 평가 루브릭 (100점 만점, 실점 입력)")
        rubric_df, scores_dict, total_score, total_points = make_rubric(task_type, level)
        st.dataframe(rubric_df, use_container_width=True)

        # CSV 다운로드(점수 포함)
        out_df = rubric_df.copy()
        out_df["학생명"] = student or ""
        out_df["유형"] = task_type
        out_df["수준"] = level
        out_df["총점"] = total_score
        csv = out_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ 루브릭+점수 CSV", data=csv, file_name=f"rubric_{student or 'student'}.csv", mime="text/csv")

    with TAB3:
        st.markdown("## 🧡 개인 맞춤 피드백 생성기")
        fb = feedback_suggestions()
        col1, col2, col3 = st.columns(3)
        with col1:
            pos = st.multiselect("강점 선택", fb["강점"])
        with col2:
            imp = st.multiselect("개선 제안", fb["개선"])
        with col3:
            nxt = st.multiselect("다음 단계", fb["다음 단계"])

        auto_fb = []
        if strengths:
            auto_fb.append(f"강점 반영: {', '.join(strengths)}✨")
        if needs:
            auto_fb.append(f"보완 과제: {', '.join(needs)}✅")
        final_fb = "\n".join(pos + imp + nxt + auto_fb) or "선택한 항목이 없습니다."
        st.text_area("✍️ 자동 피드백", final_fb, height=200)

        st.download_button(
            "⬇️ 피드백 TXT",
            data=final_fb,
            file_name=f"feedback_{student or 'student'}.txt",
            mime="text/plain"
        )

    with TAB4:
        st.markdown("## 🧰 스캐폴드 & 발문 템플릿")
        st.markdown("### 🔑 레벨별 힌트")
        for h in scaffold:
            st.markdown(f"- {h}")
        st.markdown("### 🧩 표현 뱅크")
        for k, v in SCAFFOLDS.items():
            st.markdown(f"**{k}**: " + ", ".join(v))
        st.markdown("### ❓비판적 발문 예시")
        qs = [
            "What assumptions does the writer make?",
            "Which evidence is most convincing, and why?",
            "How would the conclusion change in a different context?",
        ]
        st.markdown("\n".join([f"- {q}" for q in qs]))
        st.markdown("### 📎 출처 가이드")
        st.info("신뢰할 수 있는 출처 우선: 정부/공공기관, 국제기구, 학술지, 교과서/전문서, 주요 언론. 블로그·위키는 2차 출처로만.")
        st.code(
            "In-text: (Author, 2024) / [WHO, 2024]\nReference: Author. (2024). *Title*. Publisher/Website. URL",
            language="text"
        )

    with TAB5:
        st.markdown("## 👥 다인 배치 생성")
        st.caption("CSV 업로드 예시: name,level,career,task_type,categories(쉼표구분),time,length,min_sources")
        up = st.file_uploader("명단 CSV 업로드", type=["csv"])
        if up is not None:
            df = pd.read_csv(up)
            results = []
            for _, row in df.iterrows():
                nm = str(row.get("name","학생"))
                lv = str(row.get("level", level))
                car = str(row.get("career", career if career != "(선택 안 함)" else "")) or None
                tt = str(row.get("task_type", task_type))
                cats = str(row.get("categories", ",".join(categories))).split(',') if str(row.get("categories","")) else categories
                tm = int(row.get("time", time_min))
                ln = str(row.get("length", length))
                ms = int(row.get("min_sources", min_sources))
                seed_from(nm, lv, tt, tuple(cats), tm, ln, car, ms)
                tp = pick_topic(cats, lv, car)
                pr = make_prompt(tt, lv, tp, tm, ln, ms)
                results.append({
                    "name": nm,
                    "level": lv,
                    "career": car,
                    "task_type": tt,
                    "topic": tp,
                    "prompt": pr,
                    "min_sources": ms
                })
            out_df = pd.DataFrame(results)
            st.dataframe(out_df[["name","level","career","task_type","topic"]], use_container_width=True, height=320)

            # 다운로드: JSON/MD
            st.download_button(
                "⬇️ JSON 내보내기",
                data=json.dumps(results, ensure_ascii=False, indent=2),
                file_name="batch_tasks.json",
                mime="application/json",
            )

            md_buf = io.StringIO()
            for r in results:
                md_buf.write(f"\n\n## {r['name']} — {r['task_type']} ({r['level']})\n\n{r['prompt']}\n")
            st.download_button(
                "⬇️ Markdown 모음",
                data=md_buf.getvalue(),
                file_name="batch_tasks.md",
                mime="text/markdown",
            )

else:
    with TAB1:
        st.info("좌측에서 정보를 입력하고 **과제 생성하기**를 눌러 시작하세요 ✨")
    with TAB2:
        st.caption("생성 후 100점 만점 루브릭에서 실점을 입력해 총점을 계산하세요.")
    with TAB3:
        st.caption("피드백은 체크만으로도 빠르게 작성됩니다.")
    with TAB4:
        st.caption("레벨별 스캐폴드와 발문 템플릿, 출처 가이드를 제공합니다.")
    with TAB5:
        st.caption("CSV로 여러 학생 과제를 한 번에 만들 수 있습니다.")

# =====================
# 🔒 무결성·학업 윤리 안내
# =====================
st.divider()
st.caption(
    """
🔐 *Academic Integrity*: 본 앱은 학생의 자기주도적 작성과 교사의 평가를 돕기 위한 도구입니다. 
출처 표기, 인용 규칙, 표절 방지를 지도하며 과도한 자동작성에 의존하지 않도록 안내하세요.
"""
)
