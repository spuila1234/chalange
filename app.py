# 경로 : app.py 
#============ # 수집대상 데이터 ==============
# 목록페이지 : title(도서제목), price(가격), 
# availability(재고상태), rating(평점), detail_url(상세페이지 url)
# 상세페이지 : category(카테고리), description(도서설명), 
# upc(상품코드), num_reviews(리뷰수)
#===========================================

#=============== 0. 도구설정 =================
import requests
from bs4 import BeautifulSoup
from app_step02 import parse_detail, to_llm_record
import time
import pandas as pd
import json
#============================================

#========= 1. 목록페이지 HTML 수집 ============
url = "https://books.toscrape.com/"
response = requests.get(url, timeout=20)      # 20초 지나도 답 없으면 그냥 에러 내고 다음으로 넘어가
response.raise_for_status()                   # 사이트 접속에 실패하면 에러를 알려줌
html = response.text                          # HTML 정보를 텍스트 덩어리로 html 변수에 담아라(예 : 한줄로 쭉 써진 문자열 상태)  
soup = BeautifulSoup(html, "html.parser")     # 덩어리진 텍스트를 다시 구조화된 객체로 만들어라  
#============================================   > 뽑아다 쓰기 좋은 상태로 정리한 것 (예: 목차, 장, 절, 문단으로 나누어 정리)  

#========= 2. 목록페이지 데이터 추출 ============
items =soup.select("article.product_pod")     # 책 정보 덩어리들을 따로 떼와 items라는 변수에 담아라     

rows = []                                     # rows라는 변수에 리스트 형태로 담아라
BASE_URL = "https://books.toscrape.com/"

for item in items :                                          # 위 items 안에서 작은 덩어리씩 떼올거야
    a_tag = item.select_one('h3 a')                          # a_tag는 'h3 a' 부분에서 떼오고
    title = a_tag["title"]                                   # title은 title에서 
    
    relative_url = a_tag["href"]                             # 상대경로는 href에서 가져와서 
    detail_url = BASE_URL + relative_url.replace("../", "")  # 군더더기 빼고 BASE url이랑 합쳐서 detail url로 저장해
    
    # p.price_color 부분에서 텍스트 알맹이만 가져와서 price로 저장해     
    price = item.select_one("p.price_color").get_text(strip=True)  
    
    # p.instock.availability 부분에서 텍스트만 가져와(글자가 딱 달라붙지 않게 한칸 공백둬서 예쁘게) 
    availability = item.select_one("p.instock.availability").get_text(" ", strip=True)

    rating_tag = item.select_one("p.star-rating")            # p.star-rating를 가져와서 rating_tag에 담아         
    rating = rating_tag["class"][1]                          # P class의 속성이 [star-rating, three] 이렇게 되어있는데,  
                                                             # 그 중에서 1번 인덱스를 가져다 rating에 담아라  
    rows.append({                                            # rows에 아래 항목으로 싹 담아 
        "title": title,
        "price": price,
        "availability": availability,
        "rating": rating,
        "detail_url": detail_url
    })
#=============================================

#========== 4. 상세 데이터 병합 =================
new_rows = []                                               # 10개만 담개 새 rows 마련해  
for i, row in enumerate(rows[:10]):                         # rows에서 10개만 뽑아서 row에 임시로 넣을거야
    detail = parse_detail(row["detail_url"])                # 상세페이지 파서는 별도 함수로 작성
    row.update(detail)                                      # row에 상세페이지 파서로 가져온 상세정보 업데이트 할거야
    time.sleep(1)                                           # 매너있게 1초에 한개씩 하자 
    new_rows.append(row)                                    # new_rows에 디테일 업데이트한 정보들 담아 
#=============================================

#========= 5. 데이터 프레임 생성 및 정제 =========
df = pd.DataFrame(new_rows)                                            # new_rows 데이타 프레임으로 만들어
df["num_reviews"] = pd.to_numeric(df["num_reviews"], errors="coerce")  # 리뷰수를 숫자로 만들어서 데이터 프레임 num_reviews안에 덮어씌워
df["description"] = df["description"].fillna("")                       # 도서 설명도 데이터 프레임 description다가 넣고 빈칸은 공백처리해  
#=============================================

#============= 7. JSONL 파일 생성 =============
with open("books_scraping_llm.jsonl", "w", encoding="utf-8") as f:          # 제이슨 파일로 만들자!
    for _, row in df.iterrows():                                            # 데이타 프레임에서 한줄씩 꺼내오자, 인덱스 필요없어
        f.write(json.dumps(to_llm_record(row), ensure_ascii=False) + "\n")  # 만든 함수를 이용해 LLM이 좋아하는 딕셔너리로 만들자
#=============================================                                       

