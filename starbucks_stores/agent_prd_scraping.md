## 스타벅스 매장정보 수집

https://www.starbucks.co.kr/store/store_map.do

## 네트워크 메뉴를 통해 실제 데이터를 가져오는 URL

Request URL
https://www.starbucks.co.kr/store/getStore.do?r=W046V4EB3G

Request Method
POST

## 해당 Request에 대한 Header 정보

host
www.starbucks.co.kr
origin
https://www.starbucks.co.kr
referer
https://www.starbucks.co.kr/store/store_map.do
sec-ch-ua
"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"
sec-ch-ua-mobile
?0
sec-ch-ua-platform
"Windows"
sec-fetch-dest
empty
sec-fetch-mode
cors
sec-fetch-site
same-origin
user-agent
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36

## Payload

in_biz_cds=0&in_scodes=0&ins_lat=37.56682&ins_lng=126.97865&search_text=&p_sido_cd=01&p_gugun_cd=&isError=true&in_distance=0&in_biz_cd=&iend=1000&searchType=C&set_date=&rndCod=3W0EX8IZPC&all_store=0&T03=0&T01=0&T27=0&T12=0&T09=0&T30=0&T05=0&T22=0&T21=0&T36=0&T43=0&Z9999=0&T64=0&T66=0&P02=0&P10=0&P50=0&P20=0&P60=0&P30=0&P70=0&P40=0&P80=0&whcroad_yn=0&P90=0&P01=0&new_bool=0

## 응답 예시 (JSON 의 일부 정보)

"list" 하위의 모든 정보 수집하기
{
"list": [
{

## 수집 내역

p_sido_cd=01 부터 17까지 전국 스타벅스 매장 정보를 수집하는 파이썬 코드를 작성할 것!
중간에 수집되는 내역을 확인할 수 있게 로그를 남길 것!
수집한 내용을 같은 폴더에 하나의 CSV파일로 저장할 것!

## 프롬프트 히스토리

프롬프트 작성시, 항상 prompt_history.md 파일에 기록할 것!
