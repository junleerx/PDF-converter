#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF to Word 변환 웹 애플리케이션 (Streamlit 기반)
브라우저에서 PDF를 업로드하면 자동으로 워드 문서로 변환합니다.
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
from datetime import datetime

try:
    from pdf2image import convert_from_path
    import easyocr
    from docx import Document
    from docx.shared import Pt, Inches
    from PIL import Image
except ImportError:
    st.error("필요한 라이브러리가 설치되지 않았습니다.")
    st.code("pip install streamlit pdf2image easyocr python-docx pillow")
    st.stop()


# 페이지 설정
st.set_page_config(
    page_title="PDF → Word 변환기",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 세션 상태 초기화
if 'reader' not in st.session_state:
    st.session_state.reader = None
if 'processing' not in st.session_state:
    st.session_state.processing = False


def initialize_ocr(languages):
    """OCR 엔진 초기화"""
    if st.session_state.reader is None or \
       st.session_state.get('current_languages') != languages:
        with st.spinner(f'OCR 엔진 초기화 중... (언어: {", ".join(languages)})'):
            st.session_state.reader = easyocr.Reader(languages, gpu=False)
            st.session_state.current_languages = languages
    return st.session_state.reader


def convert_pdf_to_images(pdf_file, dpi=300):
    """PDF를 이미지로 변환"""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        tmp_file.write(pdf_file.read())
        tmp_path = tmp_file.name

    try:
        images = convert_from_path(tmp_path, dpi=dpi)
        return images
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def process_pdf_to_word(pdf_file, reader, include_images=False,
                        show_confidence=False, progress_callback=None):
    """PDF를 워드로 변환"""

    # PDF를 이미지로 변환
    if progress_callback:
        progress_callback(0.1, "PDF를 이미지로 변환 중...")

    images = convert_pdf_to_images(pdf_file)
    total_pages = len(images)

    # Word 문서 생성
    doc = Document()
    doc.add_heading('PDF to Word 변환 결과', 0)
    doc.add_paragraph(f'변환 일시: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    doc.add_paragraph(f'총 페이지 수: {total_pages}')
    doc.add_page_break()

    # 각 페이지 처리
    for page_num, image in enumerate(images, 1):
        progress = 0.1 + (0.8 * page_num / total_pages)
        if progress_callback:
            progress_callback(
                progress,
                f"페이지 {page_num}/{total_pages} 처리 중..."
            )

        # 페이지 제목
        if page_num > 1:
            doc.add_page_break()
        doc.add_heading(f'페이지 {page_num}', level=2)

        # 이미지를 임시 저장
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_img:
            image.save(tmp_img.name, 'JPEG')
            temp_image_path = tmp_img.name

        try:
            # OCR 수행
            results = reader.readtext(temp_image_path, detail=1)

            if results:
                # 원본 이미지 포함 옵션
                if include_images:
                    doc.add_picture(temp_image_path, width=Inches(6))
                    doc.add_paragraph()

                # 텍스트 추출 (위에서 아래 순서)
                results_sorted = sorted(results, key=lambda x: x[0][0][1])

                for bbox, text, confidence in results_sorted:
                    if text.strip():
                        p = doc.add_paragraph()
                        run = p.add_run(text)

                        # 신뢰도가 낮은 텍스트는 회색으로
                        if confidence < 0.5:
                            from docx.shared import RGBColor
                            run.font.color.rgb = RGBColor(128, 128, 128)

                        run.font.size = Pt(11)

                        # 신뢰도 표시 옵션
                        if show_confidence:
                            confidence_text = f" [{confidence:.1%}]"
                            conf_run = p.add_run(confidence_text)
                            conf_run.font.size = Pt(8)
                            from docx.shared import RGBColor
                            conf_run.font.color.rgb = RGBColor(150, 150, 150)
            else:
                doc.add_paragraph("[이 페이지에서 텍스트를 인식하지 못했습니다]")

        finally:
            if os.path.exists(temp_image_path):
                os.remove(temp_image_path)

    # Word 문서 저장
    if progress_callback:
        progress_callback(0.95, "워드 문서 생성 중...")

    with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_docx:
        doc.save(tmp_docx.name)
        docx_path = tmp_docx.name

    if progress_callback:
        progress_callback(1.0, "완료!")

    return docx_path


def main():
    """메인 애플리케이션"""

    # 헤더
    st.title("📄 PDF → Word 변환기")
    st.markdown("스캔된 PDF 문제집을 OCR로 인식하여 워드 문서로 변환합니다.")

    # 사이드바 설정
    with st.sidebar:
        st.header("⚙️ 설정")

        # 언어 선택
        st.subheader("인식 언어")
        lang_ko = st.checkbox("한국어", value=True)
        lang_en = st.checkbox("영어", value=True)
        lang_ja = st.checkbox("일본어", value=False)
        lang_zh = st.checkbox("중국어", value=False)

        languages = []
        if lang_ko: languages.append('ko')
        if lang_en: languages.append('en')
        if lang_ja: languages.append('ja')
        if lang_zh: languages.append('zh_sim')

        if not languages:
            st.warning("최소 1개 언어를 선택해주세요!")
            languages = ['ko']

        st.divider()

        # 추가 옵션
        st.subheader("추가 옵션")
        include_images = st.checkbox(
            "원본 이미지 포함",
            value=False,
            help="변환된 워드 문서에 원본 이미지도 함께 포함합니다"
        )

        show_confidence = st.checkbox(
            "신뢰도 표시",
            value=False,
            help="인식된 텍스트의 신뢰도를 함께 표시합니다"
        )

        st.divider()

        # 사용 방법
        st.subheader("📖 사용 방법")
        st.markdown("""
        1. PDF 파일 업로드
        2. 설정 확인
        3. '변환 시작' 버튼 클릭
        4. 완료되면 다운로드
        """)

        st.divider()

        # 정보
        st.caption("💡 첫 실행시 언어 모델을 다운로드합니다")
        st.caption("⏱ 처리 시간: 페이지당 약 10~30초")

    # 메인 영역
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("1️⃣ PDF 파일 업로드")
        uploaded_file = st.file_uploader(
            "PDF 파일을 선택하거나 드래그 앤 드롭하세요",
            type=['pdf'],
            help="스캔된 이미지 PDF 파일을 업로드해주세요"
        )

    with col2:
        if uploaded_file:
            st.success(f"✅ {uploaded_file.name}")
            st.info(f"크기: {uploaded_file.size / 1024:.1f} KB")

    # 변환 버튼
    if uploaded_file:
        st.divider()

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 변환 시작", type="primary", use_container_width=True):
                st.session_state.processing = True

        # 변환 처리
        if st.session_state.processing:
            try:
                # OCR 엔진 초기화
                reader = initialize_ocr(languages)

                # 진행률 표시
                progress_bar = st.progress(0)
                status_text = st.empty()

                def update_progress(progress, message):
                    progress_bar.progress(progress)
                    status_text.text(message)

                # 변환 실행
                docx_path = process_pdf_to_word(
                    uploaded_file,
                    reader,
                    include_images=include_images,
                    show_confidence=show_confidence,
                    progress_callback=update_progress
                )

                # 완료
                st.balloons()
                st.success("✨ 변환이 완료되었습니다!")

                # 다운로드 버튼
                output_filename = Path(uploaded_file.name).stem + ".docx"

                with open(docx_path, 'rb') as f:
                    st.download_button(
                        label="📥 워드 문서 다운로드",
                        data=f,
                        file_name=output_filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        type="primary",
                        use_container_width=True
                    )

                # 임시 파일 삭제
                if os.path.exists(docx_path):
                    os.remove(docx_path)

            except Exception as e:
                st.error(f"❌ 오류 발생: {str(e)}")
                st.exception(e)

            finally:
                st.session_state.processing = False

    else:
        st.info("👆 PDF 파일을 업로드해주세요")

    # 푸터
    st.divider()
    with st.expander("❓ 자주 묻는 질문"):
        st.markdown("""
        **Q: 어떤 PDF 파일을 사용할 수 있나요?**
        A: 스캔된 이미지나 사진으로 된 PDF 파일을 지원합니다. 텍스트 선택이 가능한 일반 PDF도 변환할 수 있습니다.

        **Q: 처리 시간이 얼마나 걸리나요?**
        A: 페이지당 약 10~30초 소요됩니다. 10페이지 문서는 약 3~5분 정도 걸립니다.

        **Q: 인식률이 낮아요**
        A: 원본 이미지의 품질이 중요합니다. 가능하면 300 DPI 이상으로 스캔해주세요.

        **Q: 수식은 인식되나요?**
        A: 간단한 수식은 인식되지만, 복잡한 수식은 정확하지 않을 수 있습니다.

        **Q: 다른 언어도 지원하나요?**
        A: 왼쪽 사이드바에서 일본어, 중국어 등 다양한 언어를 추가로 선택할 수 있습니다.
        """)


if __name__ == "__main__":
    main()
