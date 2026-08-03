import streamlit as st
import requests
import datetime
import json
import pandas as pd  # Ensure pandas is imported
import plotly.express as px  # Import Plotly Express for plotting

# '어제' 날짜를 한국 시간 기준으로 구하기
def get_yesterday_date_korean():
    korean_time = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
    yesterday = korean_time - datetime.timedelta(days=1)
    return yesterday.strftime('%Y%m%d')

# KOBIS API를 통해 박스오피스 데이터 가져오기
def get_box_office_data(date):
    kobis_key = st.secrets["KOBIS_KEY"]
    url = f"https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json?key={kobis_key}&targetDt={date}"
    response = requests.get(url)
    return response.json()

# API 응답을 처리하고 데이터를 가져오기
def process_box_office_data(data):
    if "faultInfo" in data:
        return None, data["faultInfo"]["message"]
    daily_box_office_list = data.get('boxOfficeResult', {}).get('dailyBoxOfficeList', [])
    if not daily_box_office_list:
        return None, "영화 목록이 비어 있습니다. 조회 날짜를 확인하세요."
    return daily_box_office_list, None

# 주요 데이터를 표와 그래프로 표시
def display_box_office_data(box_office_list):
    if box_office_list:
        # DataFrame으로 변환
        df = pd.DataFrame(box_office_list)

        # 숫자 데이터를 숫자로 변환
        df[['rank', 'audiCnt', 'audiAcc', 'scrnCnt']] = df[['rank', 'audiCnt', 'audiAcc', 'scrnCnt']].apply(pd.to_numeric)

        # 순위, 영화명, 개봉일, 관객수, 누적 관객수, 스크린 수를 표로 출력
        st.table(df[['rank', 'movieNm', 'openDt', 'audiCnt', 'audiAcc', 'scrnCnt']])

        # 관객수 상위 5편을 막대 그래프로 표시 (Plotly 사용)
        top5 = df.nlargest(5, 'audiCnt')
        fig = px.bar(top5, 
                     x='audiCnt', 
                     y='movieNm',
                     orientation='h', 
                     text='audiCnt',
                     title='관객수 상위 5편',
                     labels={'audiCnt': '관객수', 'movieNm': '영화명'},
                     template='plotly_white')
        fig.update_traces(texttemplate='%{text:,}명', textposition='outside')
        fig.update_layout(yaxis={'categoryorder':'total ascending'})  # Y축 정렬
        st.plotly_chart(fig)

        # 1위 영화를 지표 카드로 크게 표시
        top_movie = df.iloc[0]
        st.metric(label="1위 영화", value=top_movie['movieNm'])
        st.metric(label="당일 관객수", value=f"{top_movie['audiCnt']:,}명")
        st.metric(label="누적 관객수", value=f"{top_movie['audiAcc']:,}명")

# Streamlit 앱 시작
def main():
    st.title("어제의 박스오피스")
    st.write("한국 영화진흥위원회 API를 통해 어제의 박스오피스 데이터를 보여줍니다.")

    # 어제 날짜
    yesterday = get_yesterday_date_korean()

    # 박스오피스 데이터 가져오기
    data = get_box_office_data(yesterday)

    # 박스오피스 데이터 처리
    box_office_list, error = process_box_office_data(data)

    # 오류 메시지 처리
    if error:
        st.error(f"데이터를 가져오는 중 오류가 발생했습니다: {error}")
    else:
        # 데이터 표시
        display_box_office_data(box_office_list)

if __name__ == "__main__":
    main()
