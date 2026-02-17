#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF to Word 변환 웹 애플리케이션
- 데모 모드: API 키 없이 이미지 방식으로 테스트 가능
- 정식 모드: Mathpix API (수식·텍스트 완벽 편집 가능)
"""

import streamlit as st
import requests
import time
import io
from pathlib import Path

st.set_page_config(
    page_title="PDF → Word 변환기",
    page_icon="📄",
    layout="centered",
)

MATHPIX_API_URL = "https://api.mathpix.com/v3/pdf"


# ─────────────────────────────────────────────
# 데모 모드: 이미지 직접 삽입 (API 키 불필요)
# ─────────────────────────────────────────────
def convert_demo(pdf_bytes: bytes, dpi: int = 200,
                 progress_callback=None) -> bytes:
    """API 키 없이 PDF 페이지를 이미지로 변환하여 Word에 삽입"""
    from pdf2image import convert_from_bytes
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    if progress_callback:
        progress_callback(0.1, "PDF 페이지 변환 중...")

    images = convert_from_bytes(pdf_bytes, dpi=dpi, fmt="png",
                                thread_count=2, use_cropbox=True)
    total = len(images)

    if progress_callback:
        progress_callback(0.2, f"총 {total}페이지. Word 문서 생성 중...")

    doc = Document()
    section = doc.sections[0]
    section.page_width  = Inches(8.27)
    section.page_height = Inches(11.69)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(section, attr, Inches(0.3))

    available_w = 8.27 - 0.6
    available_h = 11.69 - 0.6

    for i, image in enumerate(images):
        prog = 0.2 + 0.7 * i / total
        if progress_callback:
            progress_callback(prog, f"페이지 {i+1}/{total} 처리 중...")

        # 페이지 브레이크 (첫 페이지 제외)
        if i > 0:
            bp = doc.add_paragraph()
            pPr = bp._p.get_or_add_pPr()
            pb = OxmlElement("w:pageBreakBefore")
            pb.set(qn("w:val"), "true")
            pPr.append(pb)

        # 이미지 크기 계산
        img_w, img_h = image.size
        aspect = img_h / img_w
        if available_w * aspect > available_h:
            final_w = available_h / aspect
        else:
            final_w = available_w

        # 이미지 삽입
        buf = io.BytesIO()
        image.save(buf, format="PNG", optimize=True)
        buf.seek(0)

        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pPr = para._p.get_or_add_pPr()
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:before"), "0"); sp.set(qn("w:after"), "0")
        pPr.append(sp)
        para.add_run().add_picture(buf, width=Inches(final_w))

    if progress_callback:
        progress_callback(0.95, "Word 파일 저장 중...")

    out = io.BytesIO()
    doc.save(out)
    out.seek(0)

    if progress_callback:
        progress_callback(1.0, "완료!")

    return out.read()


# ─────────────────────────────────────────────
# 정식 모드: Mathpix API
# ─────────────────────────────────────────────
def upload_pdf(pdf_bytes: bytes, app_id: str, app_key: str) -> str:
    import json
    headers = {"app_id": app_id, "app_key": app_key}
    options = {
        "conversion_formats": {"docx": True},
        "math_inline_delimiters": ["$", "$"],
        "math_display_delimiters": ["$$", "$$"],
        "numbers_default_to_math": False,
        "enable_spell_check": False,
    }
    response = requests.post(
        MATHPIX_API_URL,
        headers=headers,
        files={"file": ("document.pdf", pdf_bytes, "application/pdf")},
        data={"options_json": json.dumps(options)},
        timeout=60,
    )
    if response.status_code != 200:
        raise Exception(f"업로드 실패 ({response.status_code}): {response.text}")
    pdf_id = response.json().get("pdf_id")
    if not pdf_id:
        raise Exception(f"pdf_id를 받지 못했습니다: {response.text}")
    return pdf_id


def wait_for_completion(pdf_id: str, app_id: str, app_key: str,
                        progress_callback=None, timeout: int = 300):
    headers = {"app_id": app_id, "app_key": app_key}
    start = time.time()
    while True:
        if time.time() - start > timeout:
            raise Exception("변환 시간 초과 (5분)")
        resp = requests.get(f"{MATHPIX_API_URL}/{pdf_id}",
                            headers=headers, timeout=30)
        if resp.status_code != 200:
            raise Exception(f"상태 확인 실패: {resp.text}")
        data = resp.json()
        status = data.get("status", "")
        done  = data.get("num_pages_completed", 0)
        total = data.get("num_pages", 0)
        if progress_callback and total > 0:
            progress_callback(0.2 + 0.7 * done / total,
                              f"변환 중... ({done}/{total} 페이지)")
        if status == "completed":
            return
        elif status == "error":
            raise Exception(f"Mathpix 오류: {data.get('error', '알 수 없음')}")
        time.sleep(2)


def download_docx(pdf_id: str, app_id: str, app_key: str) -> bytes:
    headers = {"app_id": app_id, "app_key": app_key}
    resp = requests.get(f"{MATHPIX_API_URL}/{pdf_id}.docx",
                        headers=headers, timeout=60)
    if resp.status_code != 200:
        raise Exception(f"다운로드 실패 ({resp.status_code}): {resp.text}")
    return resp.content


def convert_mathpix(pdf_bytes: bytes, app_id: str, app_key: str,
                    progress_callback=None) -> bytes:
    if progress_callback:
        progress_callback(0.05, "Mathpix에 PDF 업로드 중...")
    pdf_id = upload_pdf(pdf_bytes, app_id, app_key)
    if progress_callback:
        progress_callback(0.15, f"업로드 완료. 변환 시작...")
    wait_for_completion(pdf_id, app_id, app_key, progress_callback)
    if progress_callback:
        progress_callback(0.95, "Word 파일 다운로드 중...")
    docx = download_docx(pdf_id, app_id, app_key)
    if progress_callback:
        progress_callback(1.0, "완료!")
    return docx


# ─────────────────────────────────────────────
# UI
# ─────────────────────────────────────────────
def main():
    st.title("📄 PDF → Word 변환기")

    # ── 모드 선택 ──
    st.subheader("⚙️ 변환 모드 선택")
    mode = st.radio(
        "",
        options=["🧪 데모 모드 (API 키 불필요)", "✅ 정식 모드 (Mathpix API)"],
        horizontal=True,
    )
    is_demo = mode.startswith("🧪")

    if is_demo:
        st.info(
            "**데모 모드**: API 키 없이 바로 테스트 가능합니다.\n\n"
            "PDF 페이지를 이미지로 변환하여 Word에 삽입합니다. "
            "레이아웃·그림은 완벽하게 보존되지만 텍스트 편집은 불가합니다."
        )
        dpi = st.select_slider(
            "이미지 해상도 (DPI) — 높을수록 선명, 파일 크기 증가",
            options=[150, 200, 250, 300],
            value=200,
        )
    else:
        st.success(
            "**정식 모드**: Mathpix API로 수식·텍스트 모두 편집 가능하게 변환합니다."
        )
        col1, col2 = st.columns(2)
        with col1:
            app_id = st.text_input("App ID", placeholder="your_app_id",
                                   help="mathpix.com → API Keys")
        with col2:
            app_key = st.text_input("App Key", placeholder="your_app_key",
                                    type="password")
        if not app_id or not app_key:
            st.warning("⚠️ [mathpix.com](https://mathpix.com)에서 API 키를 입력해주세요.")

    st.divider()

    # ── 파일 업로드 ──
    st.subheader("📂 PDF 파일 업로드")
    uploaded = st.file_uploader(
        "PDF 파일을 선택하거나 드래그하세요",
        type=["pdf"],
    )
    if uploaded:
        st.success(f"✅ {uploaded.name}  ({uploaded.size / 1024:.1f} KB)")

    st.divider()

    # ── 변환 실행 ──
    ready = uploaded and (is_demo or (not is_demo and app_id and app_key))

    if not ready:
        st.info("👆 위 항목을 모두 입력하면 변환 버튼이 활성화됩니다.")
    else:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            start = st.button("🚀 변환 시작", type="primary",
                              use_container_width=True)

        if start:
            progress_bar = st.progress(0)
            status_text  = st.empty()

            def update(p, msg):
                progress_bar.progress(p)
                status_text.text(msg)

            try:
                pdf_bytes = uploaded.read()

                if is_demo:
                    docx_bytes = convert_demo(pdf_bytes, dpi=dpi,
                                              progress_callback=update)
                else:
                    docx_bytes = convert_mathpix(pdf_bytes, app_id, app_key,
                                                 progress_callback=update)

                st.balloons()
                st.success("✨ 변환 완료!")

                output_name = Path(uploaded.name).stem + "_변환.docx"
                st.download_button(
                    label="📥 Word 파일 다운로드",
                    data=docx_bytes,
                    file_name=output_name,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    type="primary",
                    use_container_width=True,
                )

            except Exception as e:
                st.error(f"❌ 오류: {e}")
                import traceback
                with st.expander("상세 오류 보기"):
                    st.code(traceback.format_exc())

    # ── 모드 비교 ──
    st.divider()
    with st.expander("📊 데모 vs 정식 모드 비교"):
        st.markdown("""
        |  | 데모 모드 | 정식 모드 (Mathpix) |
        |--|-----------|-------------------|
        | API 키 | 불필요 | 필요 |
        | 비용 | 무료 | 페이지당 ~$0.004 |
        | 텍스트 편집 | ❌ (이미지) | ✅ 가능 |
        | 수식 편집 | ❌ (이미지) | ✅ Word 수식 |
        | 그림 보존 | ✅ 완벽 | ✅ 완벽 |
        | 레이아웃 | ✅ 완벽 | ✅ 완벽 |
        | 속도 | 빠름 | 페이지당 2~5초 |
        """)

    with st.expander("🔑 Mathpix API 키 발급 방법"):
        st.markdown("""
        1. [mathpix.com](https://mathpix.com) 접속 후 가입
        2. 로그인 → 상단 메뉴 **"OCR API"** 클릭
        3. **"Keys"** 탭에서 `app_id`와 `app_key` 복사
        4. 위 정식 모드 입력란에 붙여넣기

        > 무료 플랜: 월 20페이지 무료 (카드 등록 필요)
        """)


if __name__ == "__main__":
    main()
