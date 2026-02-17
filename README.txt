===============================================
PDF 문제집 → 워드 변환 프로그램 사용 가이드
===============================================

■ 프로그램 소개
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
스캔한 이미지 PDF 파일을 OCR(광학 문자 인식)로 읽어서
워드 문서(.docx)로 변환하는 Python 스크립트입니다.

✓ 한국어/영어 텍스트 인식
✓ 스캔된 이미지에서 텍스트 추출
✓ 자동으로 워드 문서 생성


■ 설치 방법
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1단계: Python 설치 확인
   - Python 3.7 이상 필요
   - 확인: 명령 프롬프트나 터미널에서 "python --version" 입력

2단계: 필요한 라이브러리 설치
   명령 프롬프트(Windows) 또는 터미널(Mac/Linux)에서 다음 명령어 실행:

   pip install pdf2image easyocr python-docx pillow

3단계: Poppler 설치 (PDF 처리에 필요)

   [Windows]
   1. https://github.com/oschwartz10612/poppler-windows/releases/ 접속
   2. 최신 버전의 "poppler-xx.xx.x_x64.zip" 다운로드
   3. 압축 해제 (예: C:\poppler)
   4. 환경 변수 PATH에 bin 폴더 추가 (예: C:\poppler\Library\bin)
      - 또는 스크립트 실행 시 poppler_path 지정

   [Mac]
   터미널에서: brew install poppler

   [Linux (Ubuntu/Debian)]
   터미널에서: sudo apt-get install poppler-utils

   [Linux (Fedora/CentOS)]
   터미널에서: sudo yum install poppler-utils


■ 사용 방법
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

기본 사용법:
   python pdf_to_word_ocr.py 문제집.pdf

   → 같은 폴더에 "문제집.docx"가 생성됩니다.


고급 옵션:

1) 출력 파일명 지정:
   python pdf_to_word_ocr.py 문제집.pdf --output 결과.docx

2) 언어 설정 (한국어만):
   python pdf_to_word_ocr.py 문제집.pdf --lang ko

3) 원본 이미지도 포함:
   python pdf_to_word_ocr.py 문제집.pdf --with-images

4) 여러 옵션 조합:
   python pdf_to_word_ocr.py 문제집.pdf --output 결과.docx --lang ko --with-images


■ Windows에서 Poppler 경로 지정이 필요한 경우
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
환경 변수 설정이 어려운 경우, 스크립트 19번째 줄 근처에서
convert_from_path 함수에 poppler_path 매개변수를 추가하세요:

수정 전:
   images = convert_from_path(pdf_path, dpi=300)

수정 후:
   images = convert_from_path(pdf_path, dpi=300,
                             poppler_path=r'C:\poppler\Library\bin')


■ 주의사항
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• 첫 실행 시 언어 모델을 자동으로 다운로드하므로 시간이 걸립니다
  (약 100~200MB, 한 번만 다운로드됨)

• OCR 인식률은 원본 이미지의 품질에 따라 다릅니다
  - 선명한 이미지: 높은 인식률
  - 흐리거나 기울어진 이미지: 낮은 인식률

• 처리 시간은 페이지 수와 컴퓨터 성능에 따라 다릅니다
  (페이지당 약 10~30초)

• 수식이나 특수 기호는 정확하게 인식되지 않을 수 있습니다


■ 문제 해결
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Q: "ModuleNotFoundError" 오류가 발생해요
A: pip install 명령어로 라이브러리를 다시 설치하세요

Q: "Poppler not found" 오류가 발생해요
A: Poppler 설치 확인 후 PATH 설정을 확인하세요

Q: 한글이 깨져서 나와요
A: --lang ko 옵션을 사용하세요
   첫 실행 시 한글 모델 다운로드가 필요합니다

Q: OCR 인식이 정확하지 않아요
A: PDF의 해상도를 높이거나, 원본 이미지를 전처리해보세요
   스크립트에서 dpi=300을 dpi=600으로 변경하면 품질이 향상됩니다

Q: 너무 느려요
A: GPU가 있다면 스크립트에서 gpu=False를 gpu=True로 변경하세요
   (CUDA 설치 필요)


■ 지원 언어
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ko (한국어), en (영어), ja (일본어), zh (중국어),
fr (프랑스어), de (독일어), es (스페인어) 등

전체 지원 언어 목록:
https://www.jaided.ai/easyocr/


■ 라이선스 및 문의
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
이 스크립트는 자유롭게 사용 및 수정 가능합니다.
문제가 발생하면 오류 메시지와 함께 문의하세요.
