# 경로 : app_step02.py

#================= 도구설정 ==================
import time
import requests
from bs4 import BeautifulSoup
import json

#========= 4. 상세 페이지 데이터 추출 ============

def parse_detail(url):                            # url 정보가 오면 그 페이지를 파싱할거야 (함수 시작)
    r = requests.get(url, timeout=20)             # url로 접속해서 받은 결과(응답)를 r에 담자 (20초까지만 기다림)
    r.raise_for_status()                          # 접속이 실패했으면 즉시 에러를 내고 멈춰라 (안전장치)
    s = BeautifulSoup(r.text, "html.parser")      # r의 내용(text)을 구조화해서 s에 담아 (이제 태그 찾기 가능)

    # 카테고리
    breadcrumb = s.select("ul.breadcrumb li a")      # ul.breadcrumb li a 부분을 가져와서 breadcrumb에 담아    
    category = breadcrumb[-1].get_text(strip=True)   # breadcrumb의 인덱스 중 맨 마지막거가 진짜 카테고리 > 그걸 담아

    # 설명
    description = ""                                     # 혹시 빈칸일지 모르니 일단 빈칸으로 정의하자 
    desc_header = s.select_one("#product_description")   # 일단 product_description 애를 좀 찾자 
    if desc_header:                                      # 찾았으면 자식 말고 바로 다음 이웃에 있는  
        p = desc_header.find_next_sibling("p")           # "p" 태그를 찾아서 변수 p에 담아   
        if p:
            description = p.get_text(" ", strip=True)    # 문단 여러줄일 수 있으니 공백넣어 예쁘게 가져와  

    # 상품 정보 테이블
    info = {}                                              # 정보테이블 정보를 담을 딕셔너리를 만들자  
    for row in s.select("table.table.table-striped tr"):   # 테이블 한 줄씩 돌면서 할거야
        key = row.select_one("th").get_text(strip=True)    # th에서 텍스트를 가져와서 key에 담을거야
        value = row.select_one("td").get_text(strip=True)  # td에서 텍스트를 가져와서 value에 담을거야
        info[key] = value                                  # info 딕셔너리에 짝 맞춰 value 넣을거야

    return {                                               # 각각의 항목에 값 넣을거야 
        "category": category,
        "description": description,
        "upc": info.get("UPC"),
        "num_reviews": info.get("Number of reviews")
    }


#========= 6. LLM 입력용 JSONL 생성 =========== 
def to_llm_record(row):                             # LLM이 좋아하게 도시락을 싸보자! 
    return {
        "source": "books.toscrape.com",             # 출처 밝히고  
        "title": row["title"],                      # 각각에 맞는거 가져와서 예쁘게 넣어
        "category": row["category"],
        "price": row["price"],
        "rating": row["rating"],
        "availability": row["availability"],
        "num_reviews": row["num_reviews"],
        "description": row["description"]
    }