from playwright.sync_api import sync_playwrighta
from datetime import datetime
from pathlib import Path
import re
import pandas as pd

BASE_URL = "https://use.neis.go.kr/jsp/main.jsp"
OUT_DIR = Path.home() / "Documents" / "neis_daily"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def today():
    return datetime.now().strftime("%Y-%m-%d")

def click_ok_modal_any_frame(page):
    ok_patterns = [r"확인", r"OK", r"예"]
    for frame in page.frames:
        for pat in ok_patterns:
            loc = frame.get_by_role("button", name=re.compile(pat))
            if loc.count() > 0:
                loc.first.click()
                return True
            loc2 = frame.locator(f"text=/{pat}/")
            if loc2.count() > 0:
                loc2.first.click()
                return True
    return False

def click_excel_any_frame(page):
    for frame in page.frames:
        loc = frame.locator("text=/엑셀\\s*내려받기/")
        if loc.count() > 0:
            loc.first.click()
            return True
    return False

def parse_and_make_outputs(src_xlsx: Path):
    """엑셀에서 필요한 컬럼만 뽑아 요약 + 배포용 엑셀 생성"""
    date_s = today()

    df = pd.read_excel(src_xlsx)  # 보통 첫 시트면 충분
    df = df.fillna("")

    # ✅ 컬럼명 후보(나이스 엑셀에서 실제 이름이 다를 수 있어 후보를 넉넉히)
    col_map_candidates = {
        "대상": ["대상", "성명", "이름", "교직원명"],
        "근무상황": ["근무상황", "복무", "복무상황", "근태", "상태"],
        "목적지": ["목적지", "출장지", "행선지"],
        "기간": ["기간", "일시", "시간", "출발~도착", "근무기간"],
        "부서": ["부서", "부서명", "소속"],
    }

    def pick_col(cands):
        for c in cands:
            if c in df.columns:
                return c
        return None

    picked = {k: pick_col(v) for k, v in col_map_candidates.items()}
    use_cols = [v for v in picked.values() if v is not None]

    if not use_cols:
        raise RuntimeError(f"엑셀에서 인식 가능한 컬럼을 못 찾았습니다. 실제 컬럼명: {list(df.columns)}")

    view = df[use_cols].copy()

    # 컬럼명을 표준명으로 바꾸기
    rename_dict = {picked[k]: k for k in picked if picked[k] is not None}
    view = view.rename(columns=rename_dict)

    # ✅ 요약문 만들기(근무상황별 대상자 목록)
    summary_lines = [f"[{date_s}] 부서 일일근무상황 요약"]

    if "근무상황" in view.columns and "대상" in view.columns:
        g = view.groupby("근무상황")["대상"].apply(lambda x: ", ".join([str(n).strip() for n in x if str(n).strip()]))
        for status, names in g.items():
            if names:
                summary_lines.append(f"- {status}: {names}")

    # 목적지/기간까지 포함해 조금 더 상세 요약(가능한 경우)
    if {"대상","근무상황","목적지","기간"}.issubset(view.columns):
        summary_lines.append("")
        summary_lines.append("상세(대상/근무/목적지/기간):")
        for _, r in view.iterrows():
            summary_lines.append(f"- {r['대상']} / {r['근무상황']} / {r['목적지']} / {r['기간']}")

    summary_text = "\n".join(summary_lines)

    # ✅ 배포용 엑셀 저장
    out_xlsx = OUT_DIR / f"일일근무상황_요약_{date_s}.xlsx"
    with pd.ExcelWriter(out_xlsx, engine="openpyxl") as w:
        view.to_excel(w, index=False, sheet_name="오늘자")
        pd.DataFrame({"요약": summary_lines}).to_excel(w, index=False, sheet_name="요약")

    return out_xlsx, summary_text, view.columns.tolist()

def download_excel():
    date_s = today()
    save_path = OUT_DIR / f"일일근무상황_{date_s}.xlsx"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context(accept_downloads=True)
        page = ctx.new_page()

        # 브라우저 기본 alert/confirm 자동 승인
        page.on("dialog", lambda d: d.accept())

        page.goto(BASE_URL)

        input("\n[1] 로그인 완료 후 Enter\n")
        input("\n[2] 일일근무상황조회 화면으로 이동 + 조회 완료(표 보임) 후 Enter\n")

        with page.expect_download(timeout=60000) as d:
            # 엑셀내려받기 클릭
            try:
                page.click("text=/엑셀\\s*내려받기/", timeout=3000)
            except Exception:
                ok = click_excel_any_frame(page)
                if not ok:
                    raise RuntimeError("엑셀내려받기 버튼을 찾지 못했습니다(프레임/셀렉터 확인 필요).")

            # 확인 모달 처리
            page.wait_for_timeout(300)
            click_ok_modal_any_frame(page)

        download = d.value
        download.save_as(str(save_path))
        browser.close()

    return save_path

if __name__ == "__main__":
    src = download_excel()
    print("다운로드 완료:", src)

    out_xlsx, summary, cols = parse_and_make_outputs(src)
    print("\n--- 추출된 컬럼(표준화 후) ---")
    print(cols)

    print("\n--- 요약문 ---")
    print(summary)

    print("\n배포용 요약 엑셀 저장:", out_xlsx)
