# -*- coding: utf-8 -*-
"""
엑셀 시트1(가로형) → 시트2(세로형 SKU단위) 변환 프로그램
- 사이즈 매핑: S=090, M=095, L=100, XL=105
- 온라인 수량 → 공홈(0.7) / 무신사(0.3) 분배
"""

import openpyxl
import re
import os
from pathlib import Path

# 설정
# 사용자 지정: S=090, M=095, L=100, XL=105 (XXL은 미지정으로 제외 가능)
SIZE_MAP = {
    "S": "090",
    "M": "095",
    "L": "100",
    "XL": "105",
    "XXL": "110",
    "FREE": "999",
}
GONGHOM_RATIO = 0.7
MUSINSA_RATIO = 0.3
SIZE_COLUMNS = ["S", "M", "L", "XL", "XXL"]


def is_style_code(val):
    """스타일코드 패턴: 영문+숫자 조합, 8~12자 (예: SPPPF23U08, SPRLF25U01)"""
    if not val or not isinstance(val, str):
        return False
    s = str(val).strip()
    if len(s) < 8 or len(s) > 12:
        return False
    return bool(re.match(r"^[A-Z0-9]{8,12}$", s.upper()))


def is_color_code(val):
    """컬러코드: 2자리 숫자 또는 2자 이내 영숫자 (39, 10, 51, 84, 99, AC 등)"""
    if val is None:
        return False
    s = str(val).strip()
    if not s:
        return False
    # 5자리 그룹코드(39900, 25900 등) 제외
    if len(s) >= 4 and s.isdigit():
        return False
    return len(s) <= 3 and (s.isdigit() or re.match(r"^[A-Z0-9]{1,3}$", s.upper()))


def format_color_code(code):
    """컬러코드를 2자리로 포맷"""
    s = str(code).strip().upper()
    if len(s) == 1:
        return "0" + s
    return s[:2] if len(s) >= 2 else s.zfill(2)


def create_sku(style_code, color_code, size_code):
    """15자리 SKU 생성: 스타일(10) + 컬러(2) + 사이즈(3)"""
    style = str(style_code).strip().upper()[:10]
    color = format_color_code(color_code)
    size = str(size_code).zfill(3)
    return style + color + size


def find_online_column_indices(header_row):
    """
    헤더 행에서 '온라인' 구간의 S,M,L,XL,XXL 열 인덱스 찾기.
    구조: TOTAL, S, M, L, XL, XXL (오프라인) | TOTAL, S, M, L, XL, XXL (온라인) | ...
    두 번째 S~XXL 블록이 온라인
    """
    order = ["S", "M", "L", "XL", "XXL"]
    found = []
    for idx, cell in enumerate(header_row):
        val = str(cell).strip().upper() if cell else ""
        if val in order:
            found.append((val, idx))
    # 두 번째 블록 (5~9번째) = 온라인
    if len(found) >= 10:
        return {name: idx for name, idx in found[5:10]}
    return {"S": 10, "M": 11, "L": 12, "XL": 13, "XXL": 14}


def parse_sheet1(ws):
    """
    시트1(가로형) 파싱 → SKU별 데이터 리스트 반환
    실제 구조: col1=스타일코드, col2=컬러코드, col3=컬러명, col11~15=온라인 S,M,L,XL,XXL
    """
    rows = list(ws.iter_rows(values_only=True))
    result = []
    current_style = None
    # 발주량: 첫 블록(5-9), 온라인: "온라인" 텍스트가 있는 블록 (리락쿠마 17-21, 분배수량 19-23 등)
    order_cols = {"S": 5, "M": 6, "L": 7, "XL": 8, "XXL": 9}
    online_cols = {"S": 17, "M": 18, "L": 19, "XL": 20, "XXL": 21}  # 리락쿠마 온라인 블록

    for row in rows:
        if not row:
            continue
        row = [None if c is None else c for c in row]
        while len(row) < 20:
            row.append(None)

        # 스타일코드 감지 (col 1)
        if row[1] and is_style_code(row[1]):
            current_style = str(row[1]).strip().upper()

        # 데이터 행: col2=컬러코드, col3=컬러명. TOTAL/그룹코드(39900 등) 스킵
        if not current_style:
            continue
        color_code_val = row[2]
        if not is_color_code(color_code_val):
            continue
        # 5자리 그룹코드 (39900, 25900, 19900 등) 스킵
        if color_code_val is not None:
            s = str(color_code_val).strip()
            if len(s) >= 4 and s.isdigit():
                continue
        if str(row[3] or "").strip().upper() == "TOTAL":
            continue

        color_code = color_code_val
        color_name = row[3] or ""

        for size_name, size_num in [("S","090"), ("M","095"), ("L","100"), ("XL","105"), ("XXL","110")]:
            online_idx = online_cols.get(size_name, None)
            if online_idx is None or online_idx >= len(row):
                continue
            try:
                online_qty = int(float(row[online_idx])) if row[online_idx] is not None else 0
            except (TypeError, ValueError):
                online_qty = 0
            if online_qty <= 0:
                continue

            order_qty = 0
            oidx = order_cols.get(size_name)
            if oidx is not None and oidx < len(row):
                try:
                    order_qty = int(float(row[oidx])) if row[oidx] is not None else 0
                except (TypeError, ValueError):
                    pass

            gonghom = int(round(online_qty * GONGHOM_RATIO))
            musinsa = online_qty - gonghom

            sku = create_sku(current_style, color_code, size_num)
            result.append({
                "단품코드": sku,
                "스타일코드": current_style,
                "컬러": color_name,
                "사이즈": size_num,
                "발주량": order_qty,
                "온라인 수량": online_qty,
                "공홈": gonghom,
                "무신사": musinsa,
            })

    return result


def convert_excel(input_path, output_path=None, sheet_index=0):
    """
    엑셀 파일의 시트1을 읽어 변환 후 출력
    """
    wb = openpyxl.load_workbook(input_path, read_only=True, data_only=True)
    sheet_names = wb.sheetnames
    ws = wb[sheet_names[sheet_index]]
    data = parse_sheet1(ws)
    wb.close()

    if output_path is None:
        base = Path(input_path)
        output_path = base.parent / (base.stem + "_변환결과.xlsx")

    # 새 워크북에 기록
    out_wb = openpyxl.Workbook()
    out_ws = out_wb.active
    out_ws.title = "안분수량(변환)"

    # 헤더
    headers = ["단품코드", "스타일코드", "컬러", "사이즈", "발주량", "온라인 수량", "공홈", "무신사"]
    for col, h in enumerate(headers, 1):
        out_ws.cell(row=1, column=col, value=h)

    for row_idx, row_data in enumerate(data, 2):
        out_ws.cell(row=row_idx, column=1, value=row_data["단품코드"])
        out_ws.cell(row=row_idx, column=2, value=row_data["스타일코드"])
        out_ws.cell(row=row_idx, column=3, value=row_data["컬러"])
        out_ws.cell(row=row_idx, column=4, value=row_data["사이즈"])
        out_ws.cell(row=row_idx, column=5, value=row_data["발주량"])
        out_ws.cell(row=row_idx, column=6, value=row_data["온라인 수량"])
        out_ws.cell(row=row_idx, column=7, value=row_data["공홈"])
        out_ws.cell(row=row_idx, column=8, value=row_data["무신사"])

    out_wb.save(output_path)
    return output_path, len(data)


if __name__ == "__main__":
    import sys
    input_file = r"c:\Users\han_jiwoong\Desktop\ANTI\C\AI_(온라인안분) 260123_긴팔티_온오프분배(1).xlsx"
    output_file = None
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]

    if not os.path.exists(input_file):
        print(f"파일을 찾을 수 없습니다: {input_file}")
        sys.exit(1)

    output_path, count = convert_excel(input_file, output_path=output_file)
    print(f"변환 완료: {count}개 SKU 생성")
    print(f"저장 경로: {output_path}")
