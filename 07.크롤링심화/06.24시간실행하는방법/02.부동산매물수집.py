# 3단계

import requests
import pandas as pd

headers = {
    'Accept': '*/*',
    'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
    'Connection': 'keep-alive',
    'Referer': 'https://begincoding.pythonanywhere.com/level1',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
    'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}

params = {
    'page': '1',
    'pageSize': '20',
}

response = requests.get('https://begincoding.pythonanywhere.com/api/articles', params=params, headers=headers)

data = []
for article in response.json():
    id = article.get('article_no', '')
    name = article.get('article_name', '')
    price = article.get('article_deal_or_warrant_price', '')
    size = article.get('article_area_size', '')
    floor = article.get('article_floor', '')
    direction = article.get('article_direction', '')

    response = requests.get(f'https://begincoding.pythonanywhere.com/level1/{id}', headers=headers)

    # 정규표현식을 이용해서 JSON 부분 찾기
    pattern = r'window\.__PRELOADED_STATE__\s*=\s*(\{.*?\});'
    match = re.search(pattern, response.text, re.DOTALL)

    if match:
        json_text = match.group(1)
        # 딕셔너리로 변환
        product_data = json.loads(json_text)

        deatil_desc = product_data.get('article_detail_desc', '')
        article_realtor_name = product_data.get('article_realtor_name', '')
        article_realtor_address = product_data.get('article_realtor_address', '')
        print(id, name, price, size, floor, direction, deatil_desc, article_realtor_name, article_realtor_address, sep='\n')
        print('-' * 30)
        data.append([name, price, size, floor, direction, deatil_desc, article_realtor_name, article_realtor_address])

    else:
        print("JSON을 찾을 수 없습니다.")

df = pd.DataFrame(data, columns=['매물명', '매물가격', '크기', '층수', '방향', '상세내용', '부동산명', '부동산주소'])
df.to_excel('mytasks/부동산매물정보.xlsx', index=False)