#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF to Word 변환 웹 애플리케이션 (Streamlit 기반 - 경량화 버전)
브라우저에서 PDF를 업로드하면 자동으로 워드 문서로 변환합니다.
Tesseract OCR 사용 (Streamlit Cloud 최적화)
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
from datetime import datetime

try:
    from pdf2image import convert_from_path
    import pytesseract
    from docx import Document
    from docx.shared import Pt, Inches
    from PIL import Image
    import cv2
    import numpy as np
except ImportError as e:
    st.error(f"필요한 라이브러리가 설치되지 않았습니다: {e}")
    st.code("pip install streamlit pdf2image pytesseract python-docx pillow opencv-python-headless")
    st.stop()


# 페이지 설정
st.set_page_config(
    page_title="PDF → Word 변환기",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 세션 상태 초기화
if 'processing' not in st.session_state:
    st.session_state.processing = False


def convert_pdf_to_images(pdf_file, dpi=200):
    """PDF를 이미지로 변환 (메모리 절약을 위해 200 DPI)"""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        tmp_file.write(pdf_file.read())
        tmp_path = tmp_file.name

    try:
        images = convert_from_path(tmp_path, dpi=dpi)
        return images
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def preprocess_image(image):
    """이미지 전처리로 OCR 정확도 향상"""
    # PIL Image를 numpy array로 변환
    img = np.array(image)

    # 그레이스케일 변환
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    else:
        gray = img

    # 이진화 (Otsu's method)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 노이즈 제거
    denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)

    return Image.fromarray(denoised)


def ocr_image(image, lang='kor+eng'):
    """이미지에서 텍스트 추출"""
    try:
        # 이미지 전처리
        processed_img = preprocess_image(image)

        # OCR 수행
        text = pytesseract.image_to_string(processed_img, lang=lang)
        return text.strip()
    except Exception as e:
        return f"[OCR 오류: {str(e)}]"


def process_pdf_to_word(pdf_file, lang='kor+eng', include_images=False,
                        progress_callback=None):
    """PDF를 워드로 변환"""

    # PDF를 이미지로 변환
    if progress_callback:
        progress_callback(0.1, "PDF를 이미지로 변환 중...")

    images = convert_pdf_to_images(pdf_file)
    total_pages = len(images)

    # 페이지 수 제한 (메모리 절약)
    if total_pages > 20:
        st.warning("⚠️ 무료 버전은 최대 20페이지까지만 처리할 수 있습니다.")
        images = images[:20]
        total_pages = 20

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

        try:
            # 원본 이미지 포함 옵션
            if include_images:
                # 이미지를 임시 저장
                with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_img:
                    image.save(tmp_img.name, 'PNG')
                    doc.add_picture(tmp_img.name, width=Inches(6))
                    os.remove(tmp_img.name)
                doc.add_paragraph()

            # OCR 수행
            text = ocr_image(image, lang=lang)

            if text:
                # 텍스트 추가
                paragraphs = text.split('\n')
                for para in paragraphs:
                    if para.strip():
                        p = doc.add_paragraph(para)
                        p.style.font.size = Pt(11)
            else:
                doc.add_paragraph("[이 페이지에서 텍스트를 인식하지 못했습니다]")

        except Exception as e:
            doc.add_paragraph(f"[페이지 처리 중 오류: {str(e)}]")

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
    st.info("💡 **경량화 버전**: Tesseract OCR을 사용하여 빠르고 효율적으로 작동합니다!")

    # 사이드바 설정
    with st.sidebar:
        st.header("⚙️ 설정")

        # 언어 선택
        st.subheader("인식 언어")
        lang_ko = st.checkbox("한국어", value=True)
        lang_en = st.checkbox("영어", value=True)

        # 언어 코드 생성
        lang_codes = []
        if lang_ko:
            lang_codes.append('kor')
        if lang_en:
            lang_codes.append('eng')

        if not lang_codes:
            st.warning("최소 1개 언어를 선택해주세요!")
            lang_codes = ['kor']

        lang_string = '+'.join(lang_codes)

        st.divider()

        # 추가 옵션
        st.subheader("추가 옵션")
        include_images = st.checkbox(
            "원본 이미지 포함",
            value=False,
            help="변환된 워드 문서에 원본 이미지도 함께 포함합니다"
        )

        st.divider()

        # 제한사항 안내
        st.subheader("⚠️ 제한사항")
        st.caption("• 최대 20페이지")
        st.caption("• 페이지당 약 10~30초")
        st.caption("• 고품질 이미지 권장")

        st.divider()

        # 사용 방법
        st.subheader("📖 사용 방법")
        st.markdown("""
        1. PDF 파일 업로드
        2. 설정 확인
        3. '변환 시작' 버튼 클릭
        4. 완료되면 다운로드
        """)

    # 메인 영역
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("1️⃣ PDF 파일 업로드")
        uploaded_file = st.file_uploader(
            "PDF 파일을 선택하거나 드래그 앤 드롭하세요",
            type=['pdf'],
            help="스캔된 이미지 PDF 파일을 업로드해주세요 (최대 20페이지)"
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
                # 진행률 표시
                progress_bar = st.progress(0)
                status_text = st.empty()

                def update_progress(progress, message):
                    progress_bar.progress(progress)
                    status_text.text(message)

                # 변환 실행
                docx_path = process_pdf_to_word(
                    uploaded_file,
                    lang=lang_string,
                    include_images=include_images,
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
                import traceback
                st.code(traceback.format_exc())

            finally:
                st.session_state.processing = False

    else:
        st.info("👆 PDF 파일을 업로드해주세요")

    # 푸터
    st.divider()
    with st.expander("❓ 자주 묻는 질문"):
        st.markdown("""
        **Q: 어떤 PDF 파일을 사용할 수 있나요?**
        A: 스캔된 이미지나 사진으로 된 PDF 파일을 지원합니다.

        **Q: 처리 시간이 얼마나 걸리나요?**
        A: 페이지당 약 10~30초 소요됩니다. 10페이지는 약 3~5분입니다.

        **Q: 인식률이 낮아요**
        A: 원본 이미지의 품질이 중요합니다. 선명한 이미지를 사용해주세요.

        **Q: 20페이지 이상은 처리할 수 없나요?**
        A: 무료 버전은 메모리 제한으로 20페이지까지만 지원합니다.

        **Q: EasyOCR 버전은 없나요?**
        A: 이 버전은 Streamlit Cloud 무료 티어에 최적화되어 있습니다.
        로컬에서 실행하면 더 강력한 EasyOCR 버전을 사용할 수 있습니다.
        """)


if __name__ == "__main__":
    main()
