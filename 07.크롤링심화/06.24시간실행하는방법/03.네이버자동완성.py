# 완성하기
import requests
import pyautogui
import pandas as pd

sub_list = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅅ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
main_keyword = pyautogui.prompt('키워드를 입력해주세요')

result = []
for sub in sub_list:
    keyword = main_keyword + sub
    response = requests.get(f"https://ac.search.naver.com/nx/ac?q={keyword}&con=0&frm=nv&ans=2&r_format=json&r_enc=UTF-8&r_unicode=0&t_koreng=1&run=2&rev=4&q_enc=UTF-8&st=100&ackey=pb3lpasi&_")
    data = response.json()
    for item in data['items'][0]:
        print(item[0])
        result.append(item[0])

    # 데이터 프레임 만들기
    df = pd.DataFrame(result, columns=['키워드'])
    df.to_excel(f'네이버자동완성_{main_keyword}.xlsx', index=False)