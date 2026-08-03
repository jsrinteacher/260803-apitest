import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
import pytz

# 페이지 설정
st.set_page_config(page_title="어제의 박스오피스", layout="wide")
st.title("🎬 어제의 박스오피스")

# 한국 시간대 설정
kst = pytz.timezone('Asia/Seoul')

# 어제 날짜를 한국 시간 기준으로 계산
today_kst = datetime.now(kst).date()
yesterday = today_kst - timedelta(days=1)
target_date = yesterday.strftime('%Y%m%d')  # yyyymmdd 형식

# 스트림릿 비밀 금고에서 인증키 불러오기
try:
    api_key = st.secrets["KOBIS_KEY"]
except KeyError:
    st.error("❌ 설정 오류: 비밀 금고에서 KOBIS_KEY를 찾을 수 없습니다.")
    st.stop()

# KOBIS API 요청
url = "https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json"
params = {
    "key": api_key,
    "targetDt": target_date
}

try:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()  # HTTP 오류 확인
except requests.exceptions.Timeout:
    st.error("⏱️ 요청 시간 초과: KOBIS 서버 응답이 없습니다. 잠시 후 다시 시도해주세요.")
    st.stop()
except requests.exceptions.ConnectionError:
    st.error("🌐 연결 오류: 인터넷 연결을 확인해주세요.")
    st.stop()
except requests.exceptions.RequestException as e:
    st.error(f"🔌 요청 오류: {str(e)}")
    st.stop()

# API 응답 데이터 파싱
try:
    data = response.json()
except ValueError:
    st.error("📄 응답 오류: API 응답이 유효한 JSON이 아닙니다.")
    st.stop()

# API 오류 확인 (faultInfo가 있으면 인증키 또는 날짜 문제)
if "faultInfo" in data:
    fault = data["faultInfo"]
    st.error(f"⚠️ API 오류: {fault.get('message', '알 수 없는 오류')}\n\n"
             f"확인 사항:\n"
             f"• 비밀 금고의 KOBIS_KEY가 올바른지 확인하세요.\n"
             f"• 조회 날짜({yesterday})가 KOBIS 집계 날짜 범위에 포함되는지 확인하세요.")
    st.stop()

# 박스오피스 데이터 추출
box_office_result = data.get("boxOfficeResult", {})
daily_box_office_list = box_office_result.get("dailyBoxOfficeList", [])

# 영화 목록이 비어 있는 경우
if not daily_box_office_list:
    st.warning("📭 영화 데이터를 찾을 수 없습니다.\n\n"
               "확인 사항:\n"
               f"• 조회 날짜: {yesterday} (한국 시간 기준)\n"
               "• 이 날짜가 KOBIS 집계 대상 범위에 포함되는지 확인하세요.")
    
