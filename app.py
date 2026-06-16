from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st


APP_NAME = "서비스 문구 제작기"
PROJECT_DIR = Path(__file__).resolve().parent
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
TEXT_EXTENSIONS = {".txt", ".md"}
TABLE_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def find_logo_file() -> Path | None:
    """프로젝트 폴더에서 로고처럼 보이는 이미지 파일을 찾습니다."""
    keywords = ("logo", "로고", "brand", "icon")
    for file_path in PROJECT_DIR.rglob("*"):
        if not file_path.is_file() or file_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        lower_name = file_path.name.lower()
        if any(keyword in lower_name for keyword in keywords):
            return file_path
    return None


def read_text_file(file_path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return ""


def find_initial_text() -> str:
    ignored_names = {"readme.md", "app.py", "requirements.txt"}
    for file_path in PROJECT_DIR.rglob("*"):
        if (
            file_path.is_file()
            and file_path.name.lower() not in ignored_names
            and file_path.suffix.lower() in TEXT_EXTENSIONS
        ):
            text = read_text_file(file_path).strip()
            if text:
                return text[:3000]
    return ""


def read_table_file(file: Any) -> pd.DataFrame:
    name = getattr(file, "name", str(file))
    suffix = Path(name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(file)
    raise ValueError("CSV 또는 Excel 파일만 읽을 수 있습니다.")


def load_project_table_preview() -> pd.DataFrame | None:
    for file_path in PROJECT_DIR.rglob("*"):
        if not file_path.is_file() or file_path.suffix.lower() not in TABLE_EXTENSIONS:
            continue
        try:
            return read_table_file(file_path)
        except Exception:
            continue
    return None


def get_sample_data() -> dict[str, str]:
    return {
        "service_name": "클래스핏",
        "service_description": (
            "소규모 학원과 강사가 수업 일정, 수강생 공지, 과제 안내를 한곳에서 정리하고 "
            "반복 안내문을 빠르게 만들 수 있게 돕는 서비스"
        ),
        "target_customer": "수업 준비와 학부모 공지에 시간이 많이 드는 학원 원장, 강사, 교육 운영 담당자",
        "copy_goal": "서비스 랜딩페이지와 피그마 화면에 넣을 핵심 문구를 빠르게 만든다",
        "screen_structure": "히어로 영역, 문제 제기, 주요 기능 3개, 사용 흐름, 후기 영역, 신청 CTA",
        "product_info": (
            "수업 일정 관리, 공지문 초안 생성, 과제 안내 정리, 수강생별 메모, 반복 문구 템플릿 제공"
        ),
        "existing_copy": "수업 관리와 공지를 편하게 도와주는 서비스입니다.",
    }


def compact_text(value: str, fallback: str) -> str:
    cleaned = " ".join(value.split())
    return cleaned if cleaned else fallback


def tone_words(tone: str) -> dict[str, str]:
    options = {
        "친근한 말투": {
            "verb": "가볍게 시작하세요",
            "benefit": "부담을 줄이고 바로 움직일 수 있게 돕습니다",
            "cta": "지금 문구 만들어보기",
        },
        "전문적인 말투": {
            "verb": "체계적으로 정리하세요",
            "benefit": "업무 품질을 일정하게 유지하도록 돕습니다",
            "cta": "서비스 문구 생성하기",
        },
        "간결한 말투": {
            "verb": "빠르게 정리하세요",
            "benefit": "필요한 문구를 짧고 명확하게 만듭니다",
            "cta": "문구 만들기",
        },
        "설득력 있는 말투": {
            "verb": "고객이 움직이게 만드세요",
            "benefit": "핵심 가치를 분명하게 보여 주고 행동을 이끕니다",
            "cta": "전환 문구 만들기",
        },
    }
    return options.get(tone, options["전문적인 말투"])


def improve_existing_copy(existing_copy: str, service_name: str, target_customer: str, tone: str) -> list[str]:
    base = compact_text(existing_copy, f"{service_name}는 반복되는 서비스 문구 작성을 도와줍니다.")
    tone_pack = tone_words(tone)
    target = compact_text(target_customer, "고객")
    return [
        f"{service_name}는 {target}이 매번 새로 고민하던 문구를 더 빠르고 일관되게 정리하도록 돕습니다.",
        f"{base} 여기에 고객이 바로 이해할 수 있는 가치와 다음 행동을 더해 보세요.",
        f"{service_name}와 함께라면 화면 문구, 홍보 문구, 버튼 문구를 한 흐름으로 정리할 수 있습니다.",
        f"{tone_pack['benefit']}.",
    ]


def build_landing_copy(
    service_name: str,
    service_description: str,
    target_customer: str,
    copy_goal: str,
    product_info: str,
    tone: str,
) -> str:
    tone_pack = tone_words(tone)
    service = compact_text(service_name, "우리 서비스")
    description = compact_text(service_description, "반복되는 업무를 더 쉽게 처리하도록 돕는 서비스")
    target = compact_text(target_customer, "바쁜 실무자")
    goal = compact_text(copy_goal, "핵심 문구를 빠르게 만든다")
    features = [item.strip() for item in product_info.replace("\n", ",").split(",") if item.strip()]
    if not features:
        features = ["서비스 정보 정리", "화면 문구 생성", "홍보 문구 초안 작성"]
    feature_lines = "\n".join(
        f"- {feature}: {target}이 바로 이해하고 사용할 수 있도록 문구를 정리합니다."
        for feature in features[:5]
    )
    return f"""## 랜딩페이지 핵심 문구

### 히어로 헤드라인
{service}, 피그마에 바로 붙여넣는 서비스 문구를 한 번에 만드세요

### 서브카피
{description}. {target}을 위해 화면 제목, 설명 문구, 버튼 문구, 홍보글 초안까지 한 흐름으로 정리합니다.

### 핵심 가치
- {goal}
- 문구의 시작, 다듬기, 말투 조절, 화면별 정리를 한 화면에서 처리합니다.
- {tone_pack['benefit']}

### 주요 기능 문구
{feature_lines}

### CTA 문구 후보
- {tone_pack['cta']}
- 무료로 문구 초안 만들기
- 피그마용 문구 바로 정리하기

### 짧은 소개 문구
{service}는 서비스 정보를 입력하면 랜딩페이지와 피그마 화면에 필요한 문구를 빠르게 정리해 주는 글쓰기 도우미입니다.
"""


def build_figma_section_copy(screen_structure: str, service_name: str, tone: str) -> str:
    service = compact_text(service_name, "우리 서비스")
    sections = [item.strip() for item in screen_structure.replace("\n", ",").split(",") if item.strip()]
    if not sections:
        sections = ["히어로 영역", "문제 제기", "주요 기능", "사용 흐름", "CTA"]
    tone_pack = tone_words(tone)
    lines = ["## 피그마 섹션별 문구"]
    for index, section in enumerate(sections, start=1):
        lines.extend(
            [
                f"### {index}. {section}",
                f"제목: {service}로 {section}을 더 명확하게 보여 주세요",
                f"설명: 사용자가 화면을 보자마자 핵심 가치를 이해하고 다음 행동으로 넘어갈 수 있게 문구를 정리합니다.",
                f"버튼: {tone_pack['cta']}",
                "",
            ]
        )
    return "\n".join(lines).strip()


def build_promotion_copy(service_name: str, service_description: str, target_customer: str, tone: str) -> str:
    service = compact_text(service_name, "우리 서비스")
    description = compact_text(service_description, "반복 업무를 줄여 주는 서비스")
    target = compact_text(target_customer, "바쁜 실무자")
    tone_pack = tone_words(tone)
    return f"""## 홍보글 초안

{target}에게 필요한 문구 작업, 이제 매번 새로 고민하지 않아도 됩니다.

{service}는 {description}입니다. 서비스 정보와 화면 구조를 입력하면 랜딩페이지 문구, 버튼 문구, 섹션별 설명, 홍보글 초안까지 한 번에 정리합니다.

이런 분께 추천합니다.
- 피그마 화면을 만들 때 문구에서 자주 막히는 분
- 랜딩페이지 문구를 빠르게 정리해야 하는 분
- 버튼, 안내 문구, 홍보 문구의 톤을 맞추고 싶은 분

{tone_pack['verb']}. {service}로 오늘 필요한 문구 초안을 바로 만들어 보세요.
"""


def build_audience_versions(service_name: str, target_customer: str, tone: str) -> str:
    service = compact_text(service_name, "우리 서비스")
    target = compact_text(target_customer, "실무자")
    tone_pack = tone_words(tone)
    return f"""## 대상 고객별 문구 버전

### 처음 방문한 고객
{service}가 무엇을 도와주는지 한눈에 확인하고, 필요한 문구를 바로 만들어 보세요.

### 비교 중인 고객
복잡한 설정 없이 서비스 정보만 입력하면 랜딩페이지, 화면 문구, 홍보글 초안을 한 번에 비교할 수 있습니다.

### 바로 실행하고 싶은 고객
샘플을 불러오고 버튼을 누르세요. {target}에게 필요한 문구 초안이 바로 생성됩니다.

### CTA
{tone_pack['cta']}
"""


def generate_result_basic(inputs: dict[str, str], result_type: str, tone: str) -> str:
    service_name = compact_text(inputs.get("service_name", ""), "우리 서비스")
    service_description = inputs.get("service_description", "")
    target_customer = inputs.get("target_customer", "")
    copy_goal = inputs.get("copy_goal", "")
    screen_structure = inputs.get("screen_structure", "")
    product_info = inputs.get("product_info", "")
    existing_copy = inputs.get("existing_copy", "")

    sections: list[str] = []
    if result_type in {"랜딩페이지", "전체 패키지"}:
        sections.append(
            build_landing_copy(
                service_name,
                service_description,
                target_customer,
                copy_goal,
                product_info,
                tone,
            )
        )
    if result_type in {"피그마 화면 문구", "전체 패키지"}:
        sections.append(build_figma_section_copy(screen_structure, service_name, tone))
    if result_type in {"홍보글", "전체 패키지"}:
        sections.append(build_promotion_copy(service_name, service_description, target_customer, tone))
    if result_type in {"기존 문구 개선", "전체 패키지"}:
        improved = improve_existing_copy(existing_copy, service_name, target_customer, tone)
        sections.append("## 기존 문구 개선안\n\n" + "\n".join(f"- {line}" for line in improved))
    if result_type == "전체 패키지":
        sections.append(build_audience_versions(service_name, target_customer, tone))

    sections.append(
        """## 사람이 확인할 부분

- 서비스 내용과 다른 표현이 없는지 확인하세요.
- 버튼 문구가 실제 화면 행동과 맞는지 확인하세요.
- 피그마 화면 폭에 비해 문장이 너무 길면 짧게 줄이세요.
- 고객에게 보여도 되는 표현인지 마지막으로 검토하세요.
"""
    )
    return "\n\n---\n\n".join(sections)


def make_download_bytes(text: str) -> bytes:
    return text.encode("utf-8-sig")


def table_to_input_text(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    limited = df.head(10)
    return limited.to_csv(index=False)


def apply_custom_style() -> None:
    st.markdown(
        """
        <style>
        .block-container { max-width: 1160px; padding-top: 2rem; }
        .app-subtitle { color: #4b5563; font-size: 1.05rem; line-height: 1.6; }
        .small-note { color: #6b7280; font-size: 0.92rem; }
        div[data-testid="stTextArea"] textarea { font-family: "Pretendard", "Malgun Gothic", sans-serif; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title=APP_NAME, page_icon="✍️", layout="wide")
    apply_custom_style()

    logo_file = find_logo_file()
    if logo_file:
        st.image(str(logo_file), width=120)

    st.title(APP_NAME)
    st.markdown(
        '<p class="app-subtitle">서비스 정보와 화면 구조를 넣으면 랜딩페이지, 피그마 화면 문구, 홍보글, 버튼 문구를 바로 정리해 줍니다.</p>',
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("사용 방법")
        st.write("1. 샘플을 불러오거나 직접 내용을 입력합니다.")
        st.write("2. 말투와 결과물 종류를 고릅니다.")
        st.write("3. 버튼을 눌러 피그마에 붙여넣을 문구를 만듭니다.")
        st.divider()
        st.caption("현재 버전은 외부 AI API 없이 템플릿 기반으로 작동합니다.")

    sample = get_sample_data()
    initial_text = find_initial_text()
    project_table = load_project_table_preview()

    if "form_data" not in st.session_state:
        st.session_state.form_data = sample.copy()
        if initial_text:
            st.session_state.form_data["existing_copy"] = initial_text

    top_cols = st.columns([1, 1, 1])
    with top_cols[0]:
        if st.button("샘플 데이터 불러오기", use_container_width=True):
            st.session_state.form_data = sample.copy()
            st.success("샘플 데이터를 입력창에 넣었습니다.")
    with top_cols[1]:
        if st.button("입력 내용 비우기", use_container_width=True):
            st.session_state.form_data = {key: "" for key in sample}
            st.info("입력창을 비웠습니다.")
    with top_cols[2]:
        st.markdown('<p class="small-note">첨부 자료가 없어도 샘플 데이터만으로 테스트할 수 있습니다.</p>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader("TXT/MD/CSV/Excel 파일을 올리면 입력 예시로 사용할 수 있습니다.", type=["txt", "md", "csv", "xlsx", "xls"])
    if uploaded_file:
        try:
            suffix = Path(uploaded_file.name).suffix.lower()
            if suffix in TEXT_EXTENSIONS:
                content = uploaded_file.getvalue().decode("utf-8-sig", errors="replace")
                st.session_state.form_data["existing_copy"] = content[:3000]
                st.success("텍스트 파일 내용을 기존 문구 입력창에 반영했습니다.")
            else:
                uploaded_df = read_table_file(uploaded_file)
                st.dataframe(uploaded_df.head(20), use_container_width=True)
                st.session_state.form_data["product_info"] = table_to_input_text(uploaded_df)
                st.success("표 파일 내용을 상품/서비스 정보 입력창에 반영했습니다.")
        except Exception:
            st.warning("파일을 읽지 못했습니다. 샘플 데이터로 계속 진행할 수 있습니다.")

    if project_table is not None:
        with st.expander("프로젝트 폴더에서 찾은 표 자료 미리보기"):
            st.dataframe(project_table.head(10), use_container_width=True)

    data = st.session_state.form_data
    left, right = st.columns(2)
    with left:
        service_name = st.text_input("서비스명", value=data.get("service_name", ""))
        service_description = st.text_area("서비스 설명", value=data.get("service_description", ""), height=120)
        target_customer = st.text_area("대상 고객", value=data.get("target_customer", ""), height=90)
        copy_goal = st.text_input("문구의 목적", value=data.get("copy_goal", ""))
    with right:
        screen_structure = st.text_area("화면 구조", value=data.get("screen_structure", ""), height=100)
        product_info = st.text_area("상품/서비스 정보", value=data.get("product_info", ""), height=120)
        existing_copy = st.text_area("기존 문구", value=data.get("existing_copy", ""), height=100)

    option_cols = st.columns(2)
    with option_cols[0]:
        tone = st.selectbox("원하는 말투", ["전문적인 말투", "친근한 말투", "간결한 말투", "설득력 있는 말투"])
    with option_cols[1]:
        result_type = st.selectbox("결과물 종류", ["전체 패키지", "랜딩페이지", "피그마 화면 문구", "홍보글", "기존 문구 개선"])

    current_inputs = {
        "service_name": service_name,
        "service_description": service_description,
        "target_customer": target_customer,
        "copy_goal": copy_goal,
        "screen_structure": screen_structure,
        "product_info": product_info,
        "existing_copy": existing_copy,
    }
    st.session_state.form_data = current_inputs

    if st.button("문구 생성하기", type="primary", use_container_width=True):
        if not service_name.strip() and not service_description.strip() and not existing_copy.strip():
            st.warning("서비스명이나 서비스 설명을 조금만 입력해 주세요. 급하면 샘플 데이터 불러오기를 눌러도 됩니다.")
        else:
            st.session_state.generated_result = generate_result_basic(current_inputs, result_type, tone)
            st.success("문구를 생성했습니다. 아래 결과를 확인해 주세요.")

    result = st.session_state.get("generated_result", "")
    st.subheader("생성 결과")
    st.text_area("피그마나 문서에 복사해서 사용할 수 있는 문구입니다.", value=result, height=520)
    st.download_button(
        "Markdown 파일로 다운로드",
        data=make_download_bytes(result or "아직 생성된 결과가 없습니다."),
        file_name="service_copy_result.md",
        mime="text/markdown",
        use_container_width=True,
    )


if __name__ == "__main__":
    main()
