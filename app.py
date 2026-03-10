# -*- coding: utf-8 -*-
"""
엑셀 온라인안분 변환기 - Streamlit 배포용 진입점
기존 index.html을 그대로 임베드하여 UI 호환성을 유지합니다.
"""
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="엑셀 온라인안분 변환기",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# index.html 경로 (배포 시 앱 루트와 동일 디렉터리)
HTML_PATH = Path(__file__).resolve().parent / "index.html"

def main():
    if not HTML_PATH.exists():
        st.error(f"index.html을 찾을 수 없습니다: {HTML_PATH}")
        return
    html_content = HTML_PATH.read_text(encoding="utf-8")
    # 기존 HTML을 iframe으로 표시 → Streamlit CSS와 격리되어 UI가 깨지지 않음
    st.components.v1.html(html_content, height=920, scrolling=True)

if __name__ == "__main__":
    main()
