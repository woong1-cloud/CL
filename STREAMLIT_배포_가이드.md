# Streamlit 배포 가이드 & UI 호환성 검토

## 1. 배포 방법 (Streamlit Cloud)

1. 이 저장소를 GitHub에 푸시합니다.
2. [share.streamlit.io](https://share.streamlit.io) 접속 → GitHub 계정 연동.
3. **New app** → Repository: `본인계정/NONO`, Branch: `master`, Main file path: `app.py`
4. **Deploy** 클릭 후 빌드 완료 시 공개 URL이 생성됩니다.

로컬에서 먼저 확인:

```bash
cd "c:\Users\han_jiwoong\Desktop\cursor\NONO"
pip install -r requirements.txt
streamlit run app.py
```

---

## 2. UI 호환성 검토 요약

| 항목 | 상태 | 비고 |
|------|------|------|
| **레이아웃** | ✅ 호환 | `index.html`을 iframe으로 임베드하여 Streamlit CSS와 격리됨. 기존 `max-width: 560px`, flexbox 등 그대로 유지. |
| **SheetJS (xlsx)** | ✅ 호환 | CDN(`cdn.sheetjs.com`) 로드는 iframe 내에서 정상 동작. |
| **파일 업로드** | ✅ 호환 | `<input type="file">` + FileReader는 iframe 내 동일 출처로 동작. |
| **다운로드** | ✅ 호환 | `XLSX.writeFile()`로 생성한 파일은 브라우저 다운로드로 저장됨. |
| **반응형** | ✅ 호환 | `viewport`, `min-width` 등 기존 메타/스타일 유지. |
| **한글/폰트** | ✅ 호환 | `Malgun Gothic`, `Segoe UI` 등 로컬 폰트; 배포 서버에서는 시스템 폰트로 대체되어 가독성 유지. |
| **안분 비율 UI** | ✅ 호환 | 공홈/무신사/이외채널 입력·합계 표시 모두 클라이언트 JS로 처리. |
| **시트 선택** | ✅ 호환 | 드롭다운 및 시트 목록 로딩 로직 그대로 동작. |

### 2-1. 잠재적 이슈 및 대응

| 이슈 | 가능성 | 대응 |
|------|--------|------|
| iframe 높이 부족 | 낮음 | `app.py`에서 `height=920`으로 설정. 스크롤 가능. |
| 모바일에서 터치 | 낮음 | 기존 HTML이 터치 이벤트를 별도 처리하지 않음. 드래그앤드롭은 데스크톱 위주. |
| 매우 오래된 브라우저 | 낮음 | Streamlit Cloud 접속 브라우저는 대체로 최신. |

### 2-2. 결론

- **UI가 깨지지 않음.** 기존 `index.html`을 수정 없이 iframe으로만 띄우므로, 로컬에서 `index.html`을 연 것과 동일한 화면·동작을 Streamlit 배포에서도 기대할 수 있습니다.
- 배포 후 한 번만 **파일 선택 → 시트 선택 → 변환하기 → 다운로드** 흐름을 확인하면 됩니다.

---

## 3. Git 푸시 후 배포 체크리스트

- [ ] `git status` → 커밋할 변경 없음 또는 원하는 변경만 커밋
- [ ] `git push origin master` (또는 사용 중인 브랜치명)
- [ ] Streamlit Cloud에서 앱 Deploy
- [ ] 배포 URL에서 엑셀 업로드 → 변환 → 다운로드 동작 확인

---

## 4. 파일 구성 (배포에 필요한 것)

| 파일 | 용도 |
|------|------|
| `app.py` | Streamlit 진입점, index.html 임베드 |
| `index.html` | 변환기 UI (그대로 사용) |
| `requirements.txt` | streamlit, openpyxl |
| `.streamlit/config.toml` | 테마/툴바 설정 (선택) |

`팀원_사용_가이드.md`, `README.md` 등은 배포 동작에는 필수가 아니며, 문서용으로 포함해도 됩니다.
