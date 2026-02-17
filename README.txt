# 📄 PDF to Word 변환기 (경량화 버전)

스캔된 PDF 문제집을 OCR(광학 문자 인식)로 읽어서 워드 문서로 변환하는 웹 애플리케이션입니다.

**Streamlit Cloud 무료 티어 최적화 버전** - Tesseract OCR 사용

## ✨ 주요 기능

- 📸 **스캔된 이미지 인식**: 사진으로 찍거나 스캔한 PDF도 텍스트로 변환
- 🌏 **한국어/영어 지원**: 한국어와 영어 동시 인식
- 🎨 **직관적인 UI**: 드래그 앤 드롭으로 간편한 파일 업로드
- 📊 **실시간 진행률**: 변환 상태를 실시간으로 확인
- 💾 **간편한 다운로드**: 클릭 한 번으로 워드 문서 저장
- ⚡ **경량화**: 메모리 효율적으로 작동 (무료 호스팅 최적화)

## 🚀 사용 방법

1. PDF 파일을 업로드하세요 (최대 20페이지)
2. 왼쪽 사이드바에서 인식할 언어를 선택하세요
3. "변환 시작" 버튼을 클릭하세요
4. 완료되면 워드 문서를 다운로드하세요!

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **OCR**: Tesseract OCR (pytesseract)
- **PDF 처리**: pdf2image, Poppler
- **문서 생성**: python-docx
- **이미지 처리**: OpenCV, Pillow

## ⚙️ 로컬 실행

### 필수 요구사항

- Python 3.7 이상
- Poppler (PDF 처리 라이브러리)
- Tesseract OCR

### 설치 방법

1. 저장소 클론
```bash
git clone https://github.com/your-username/pdf-to-word-converter.git
cd pdf-to-word-converter
```

2. 의존성 설치
```bash
pip install -r requirements.txt
```

3. 시스템 패키지 설치

**Poppler 설치:**
- **Windows**: [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases/)
- **Mac**: `brew install poppler`
- **Linux**: `sudo apt-get install poppler-utils`

**Tesseract OCR 설치:**
- **Windows**: [Tesseract Installer](https://github.com/UB-Mannheim/tesseract/wiki)
- **Mac**: `brew install tesseract tesseract-lang`
- **Linux**: `sudo apt-get install tesseract-ocr tesseract-ocr-kor tesseract-ocr-eng`

4. 앱 실행
```bash
streamlit run web_app.py
```

5. 브라우저에서 `http://localhost:8501` 접속

## 📝 주의사항

### 무료 배포 버전 제한사항

- 최대 20페이지까지 처리 가능
- 페이지당 처리 시간: 약 10~30초
- OCR 인식률은 원본 이미지 품질에 따라 다름
- 수식이나 복잡한 기호는 정확하게 인식되지 않을 수 있음

### 권장사항

- 고화질 스캔 사용 (200 DPI 이상)
- 선명하고 기울어지지 않은 이미지
- 적절한 조명 아래에서 촬영

## 🌐 온라인 배포

이 앱은 Streamlit Community Cloud에 무료로 배포할 수 있습니다.

**배포 파일:**
- `web_app.py` - 메인 애플리케이션
- `requirements.txt` - Python 패키지 목록
- `packages.txt` - 시스템 패키지 목록 (Tesseract, Poppler)

자세한 배포 방법은 [배포_가이드.txt](배포_가이드.txt)를 참고하세요.

## 🔄 EasyOCR vs Tesseract

| 특징 | EasyOCR | Tesseract |
|------|---------|-----------|
| 인식률 | 높음 | 중간 |
| 속도 | 느림 | 빠름 |
| 메모리 | 많음 (1GB+) | 적음 (~100MB) |
| 무료 배포 | ❌ 메모리 부족 | ✅ 가능 |
| 로컬 실행 | ✅ 추천 | ✅ 가능 |

**이 버전은 Tesseract를 사용**하여 Streamlit Cloud 무료 티어에서 안정적으로 작동합니다.

로컬 환경에서 더 높은 인식률을 원하신다면, 원본 EasyOCR 버전을 사용하세요.

## 📄 라이선스

이 프로젝트는 자유롭게 사용 및 수정 가능합니다.

## 🤝 기여

버그 리포트, 기능 제안, Pull Request를 환영합니다!

## 📧 문의

문제가 발생하면 Issue를 등록해주세요.

---

Made with ❤️ using Streamlit and Tesseract OCR
