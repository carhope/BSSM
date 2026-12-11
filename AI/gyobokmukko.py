"""교복무꼬: 실행 즉시 한국 오늘 날짜의 부산소마고 1학년 복장 안내.

- Python 3.9+, 표준 라이브러리만 사용(추가 설치 불필요).
- 인터넷 필요: 기존 교복무꼬 웹의 공개 API(나이스 학사일정 중계)를 호출한다.
- 개인 학습 기록·인증키는 포함하지 않는다. 저장된 계수로 계산만 하고 재학습하지 않는다.
- 금요일 보정은 사용자 요청 규칙이며 학습 성능이 아니다.
"""
import calendar
import json
import math
import re
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://gyobokmukko.vercel.app"
KST = timezone(timedelta(hours=9))
GRADE = 1

# 저장된 학습 계수: L2 정규화 로지스틱 회귀, 부산소마고 1학년 직접 기록 14건.
INTERCEPT = -0.25875638061011946
WEIGHTS = [  # (행사 유형, 행사명 패턴, 계수)
    ("학교 의식", r"입학식|졸업식|개학식|방학식|종업식|시업식|부임|취임|기념식|시상식",
     1.7499414603258743),
    ("발표·전시", r"발표|작품전|전시|축제", 0.8489980639082894),
    ("시험", r"시험|평가|고사", -1.926089134829075),
    ("체육·활동 행사", r"체육대회|운동회|수학여행|현장체험|수련회", -0.6728534294524174),
]
BASE_PRIOR = 0.375     # 행사와 연결 못 할 때의 기본값: (필요 5+1) / (전체 14+2)
RECOMMEND_AT = 0.65    # 교복 준비를 권하는 안내 기준(검증된 최적값 아님)
FRIDAY_BONUS = 0.20    # 사용자 요청 추천 보정 +20%p, 실증된 확률 아님

# 학교 공지로 확인해 직접 저장한 복장 지시. 공지를 자동 수집하는 기능은 없다.
NOTICE = ("https://school.busanedu.net/bssm-h/na/ntt/selectNttInfo.do"
          "?mi=1019344&nttSn=53859158")
OFFICIAL = {
    "2026-12-18": "학교 체육복 착용",
    "2026-12-21": "학교 체육복 착용",
}

# 행사명 분류 규칙
VACATION = r"여름\s*방학|겨울\s*방학|학년말\s*방학|봄\s*방학"
DAY_OFF = (r"휴업|휴교|휴일|연휴|신정|설날|삼일절|3\.1절|어린이날|석가탄신일"
           r"|부처님\s*오신\s*날|현충일|광복절|추석|개천절|한글날|성탄절"
           r"|기독탄신일|선거일")
ATTEND = r"방학식|개학식|종업식|졸업식|시업식|입학식|기념식|추념식"  # 등교하는 의식
SCHOOL_RETURN = r"개학|방학식|종업식|시업식|입학식|졸업식"  # 방학이 끊기는 표시

FETCH_ERRORS = (OSError, ValueError, TypeError, HTTPException)


# ---------- 1. 일정 조회 ----------

def get_json(path):
    req = Request(BASE + path, headers={"User-Agent": "Gyobokmukko-Python/1.1"})
    with urlopen(req, timeout=15) as response:
        return json.load(response)


def parse_date(value):
    """'2026-12-11' 또는 '20261211'을 날짜로 바꾼다. 다른 형식이면 오류."""
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"알 수 없는 날짜 형식: {value!r}")


def parse_grades(value):
    """빈 값이면 전 학년(빈 집합), 아니면 학년 숫자 집합. 이상한 값이면 오류."""
    if value in (None, "", []):
        return set()
    items = value if isinstance(value, list) else re.split(r"[,\s]+", str(value))
    grades = set()
    for item in items:
        text = str(item).replace("학년", "").strip()
        if isinstance(item, bool) or (text and not text.isdigit()):
            raise ValueError(f"알 수 없는 학년 값: {value!r}")
        if text:
            grades.add(int(text))
    return grades


def fetch_month(year, month):
    """한 달 일정을 조회해 1학년 대상·취소 아닌 행사만 돌려준다."""
    last = calendar.monthrange(year, month)[1]
    params = urlencode({
        "type": "events", "office": "C10", "school": "7150658",
        "from": date(year, month, 1).isoformat(),
        "to": date(year, month, last).isoformat(),
    })
    data = get_json("/api/neis?" + params)
    if (not isinstance(data, dict) or data.get("complete") is not True
            or not isinstance(data.get("events"), list)):
        raise ValueError(f"{year}년 {month}월 학교 일정 전체를 확인하지 못했습니다.")

    events = []
    for raw in data["events"]:
        if not isinstance(raw, dict) or not isinstance(raw.get("title"), str):
            raise ValueError("일정 자료 형식이 예상과 다릅니다.")
        event = {
            "date": parse_date(raw.get("date")),
            "title": raw["title"].strip(),
            "grades": parse_grades(raw.get("grades")),
        }
        if event["grades"] and GRADE not in event["grades"]:
            continue
        if re.search(r"취소|미실시", event["title"]):
            continue
        events.append(event)
    return events


def fetch_events(today, months_around=2):
    """이번 달은 반드시 조회하고, 앞뒤 2개월은 방학 기간 판단용으로 조회한다."""
    events = fetch_month(today.year, today.month)  # 실패하면 전체 실패
    nearby_ok = True
    for delta in range(-months_around, months_around + 1):
        if delta == 0:
            continue
        index = today.year * 12 + today.month - 1 + delta
        try:
            events += fetch_month(index // 12, index % 12 + 1)
        except FETCH_ERRORS:
            nearby_ok = False
    events.sort(key=lambda e: e["date"])
    return events, nearby_ok


# ---------- 2. 판단 ----------

def is_attend(title):
    return re.search(ATTEND, title) is not None


def is_vacation(title):
    return re.search(VACATION, title) is not None and not is_attend(title)


def is_day_off(title):
    return (is_vacation(title)
            or (re.search(DAY_OFF, title) is not None and not is_attend(title)))


def vacation_between(day, events):
    """방학이 시작일·종료일에만 등록된 경우를 위한 판단.
    오늘 앞뒤에 방학 표시가 있고 그 사이에 개학 등 표시가 없으면 방학 기간으로 본다."""
    before = [e["date"] for e in events if e["date"] < day and is_vacation(e["title"])]
    after = [e["date"] for e in events if e["date"] > day and is_vacation(e["title"])]
    if not before or not after:
        return None
    start, end = max(before), min(after)
    if any(start < e["date"] < end and re.search(SCHOOL_RETURN, e["title"])
           for e in events):
        return None
    return start, end


def logistic(weight):
    return 1 / (1 + math.exp(-(INTERCEPT + weight)))


def calculate(day, events, nearby_ok=True):
    """우선순위: 공식 지시 > 방학·휴업·휴일 > 주말 > 모델 추정(+금요일 추천 보정)."""
    titles = [e["title"] for e in events if e["date"] == day]

    # 1) 확인된 공식 복장 지시가 가장 우선
    if day.isoformat() in OFFICIAL:
        return f"공식 지시: {OFFICIAL[day.isoformat()]}\n출처: {NOTICE}"

    # 2) 방학·휴업·휴일 (방학식·개학식 같은 등교 의식이 있는 날은 제외)
    if not any(is_attend(t) for t in titles):
        off = [t for t in titles if is_day_off(t)]
        if off:
            return ("교복 필요 없음 — 공식 일정상 방학·휴업·휴일입니다"
                    f" ({' / '.join(off)}).\n별도 등교 지시가 있으면 그 지시를 따르세요.")
        if not titles:
            period = vacation_between(day, events)
            if period:
                return ("교복 필요 없음 — 공식 일정의 방학 표시"
                        f"({period[0]:%m-%d}, {period[1]:%m-%d}) 사이 기간입니다.\n"
                        "별도 등교 지시가 있으면 그 지시를 따르세요.")

    # 3) 주말 + 등록된 행사 없음
    if day.weekday() >= 5 and not titles:
        return ("교복 준비 불필요 — 주말이며 등록된 등교 행사가 없습니다. "
                "별도 등교 안내를 확인하세요.")

    # 4) 모델 추정: 행사명 → 행사 유형 → 저장된 계수로 확률 계산
    matches = []
    for title in titles:
        for kind, pattern, weight in WEIGHTS:
            if re.search(pattern, title):
                matches.append((logistic(weight), kind, title))
                break

    if matches:
        probability, kind, title = max(matches)  # 겹치면 가장 높은 값
        lines = [f"교복 필요 AI 추정: {probability:.1%}",
                 f"추정 근거: '{title}' → {kind} 유형"
                 + (" (같은 날 행사 중 가장 높은 값)" if len(matches) > 1 else "")]
    else:
        probability = BASE_PRIOR
        lines = [f"기본 추정값: {probability:.1%} (근거 부족)",
                 "오늘 일정을 학습한 행사 유형과 연결하지 못해 행사 기록 전체의 "
                 "기본값을 보여줍니다. 일반 수업일 학습 자료는 없습니다."]

    if any(is_day_off(t) for t in titles):
        lines.append("방학·휴일 표시가 있지만 등교 의식이 함께 있어 등교일로 보았습니다.")
    else:
        lines.append("조회된 일정에서 오늘을 방학·휴업으로 확인하지 못했습니다. "
                     "일정 누락 가능성이 있으니 학교 안내도 확인하세요.")
    if not nearby_ok:
        lines.append("앞뒤 달 일정 일부를 확인하지 못해 방학 기간 판단이 불완전합니다.")

    # 5) 금요일 추천 보정: 확률이 아니라 사용자 요청 규칙
    if day.weekday() == 4:
        recommendation = min(0.95, probability + FRIDAY_BONUS)
        lines.append(f"금요일 추천 점수: {recommendation:.1%} "
                     "(+20%p 사용자 요청 규칙, 실제 필요 확률 아님)")
        lines.append("금요일에는 교복 착용을 권장합니다.")
    elif probability >= RECOMMEND_AT:
        lines.append("오늘은 교복을 준비하는 편을 권장합니다.")
    else:
        lines.append("평소 복장 규칙과 최신 학교 안내를 확인하세요.")

    lines.append("직접 기록 14건의 학습 모델이며 독립 정확도·확률 보정은 미검증입니다.")
    return "\n".join(lines)


# ---------- 3. 실행 ----------

def main():
    today = datetime.now(KST).date()
    print("교복무꼬 | 부산소프트웨어마이스터고 1학년")
    print(f"오늘: {today:%Y-%m-%d} ({'월화수목금토일'[today.weekday()]}) · 한국 시간")
    print("학교 일정을 자동 확인하고 있습니다…")

    try:
        events, nearby_ok = fetch_events(today)
    except FETCH_ERRORS as exc:
        print("일정 조회 실패: 확인되지 않은 확률은 표시하지 않습니다.")
        if today.isoformat() in OFFICIAL:  # 저장된 공식 지시는 조회와 무관
            print(f"저장된 공식 지시: {OFFICIAL[today.isoformat()]}\n출처: {NOTICE}")
        print("인터넷 연결과 학교 공지를 확인한 뒤 다시 실행하세요.")
        print("오류:", exc)
        return

    titles = [e["title"] for e in events if e["date"] == today]
    print("오늘 일정:", " / ".join(titles) or "등록된 행사 없음")
    print(calculate(today, events, nearby_ok))
    print("일정 출처: 나이스 교육정보개방포털 (기존 교복무꼬 공개 API 경유)")


if __name__ == "__main__":
    main()
