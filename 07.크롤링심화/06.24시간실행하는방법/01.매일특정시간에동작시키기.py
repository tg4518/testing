from datetime import datetime
from zoneinfo import ZoneInfo # 파이썬 3.9이상에서 사용 가능

# 한국 시간 기준으로 현재 시간을 가져오기
tz = ZoneInfo('Asia/Seoul')
now = datetime.now().strftime('%Y.%m.%d %H:%M:%S')
with open('07.크롤링심화/06.24시간실행하는방법/log.txt', 'a', encoding='utf-8') as f:
    f.write(f'{now}에 프로그램이 실행되었어요 😊\n')