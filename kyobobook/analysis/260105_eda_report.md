# 1. 데이터 불러오기

- 데이터 파일: kyobobook/analysis\20260105_224029_kyobo_books.csv
- 총 행 수: 200, 총 열 수: 11

# 2. 데이터 개요

## 컬럼 정보
```
제목             object
저자             object
출판사            object
발행일             int64
정가            float64
판매가             int64
리뷰 수            int64
평점            float64
페이지수          float64
판매지수/순위         int64
상세 페이지 URL     object
```

# 3. 기술통계 요약

## 수치형 변수 통계
```
         count          mean           std         min         25%         50%         75%         max
발행일      200.0  2.025330e+07   3784.671280  20251120.0  20251205.0  20251212.0  20251231.0  20260123.0
정가       200.0  2.494750e+04  35412.577525     12000.0     12000.0     24000.0     25000.0    490000.0
판매가      200.0  2.293185e+04  31776.452504     10800.0     12000.0     22000.0     22500.0    441000.0
리뷰 수     200.0  1.470000e+00      4.012430         0.0         0.0         0.0         1.0        37.0
평점       200.0  2.539400e+00      4.351884         0.0         0.0         0.0         9.5        10.0
페이지수       0.0           NaN           NaN         NaN         NaN         NaN         NaN         NaN
판매지수/순위  200.0  0.000000e+00      0.000000         0.0         0.0         0.0         0.0         0.0
```

## 범주형 변수 통계
```
           count unique                                                   top freq
제목           200    200                                    누구나 아는 나만 모르는 제미나이    1
저자           200    148                                                   김승기    4
출판사          200     64                                              커뮤니케이션북스  101
상세 페이지 URL   200    200  https://product.kyobobook.co.kr/detail/S000218941784    1
```

# 4. 결측치 및 이상치 분석

![Missing Values](eda_images/260105_missing_values.png)

## 결측치 현황
```
페이지수    200
```

![Outliers](eda_images/260105_outliers_boxplot.png)

# 5. 변수 간 관계 분석

![Correlation Heatmap](eda_images/260105_correlation_heatmap.png)

# 6. 할인율 분석

![Discount Rate](eda_images/260105_discount_rate_dist.png)

- **평균 할인율:** 6.86%

- **최대 할인율:** 10.00%

# 7. 발행 트렌드 분석

![Monthly Trend](eda_images/260105_monthly_trend.png)

# 8. 제목 키워드 분석 (워드클라우드)

![Wordcloud](eda_images/260105_wordcloud.png)

# 9. 데이터 분포 및 시각화

### 판매가 분포
![판매가 Distribution](eda_images/260105_distribution_판매가.png)

### 리뷰 수 분포
![리뷰 수 Distribution](eda_images/260105_distribution_리뷰_수.png)

### 평점 분포
![평점 Distribution](eda_images/260105_distribution_평점.png)

### 상위 10개 출판사
#### 교차표 (빈도수)
```
출판사
커뮤니케이션북스    101
한빛미디어        12
제이펍           6
길벗            6
골든래빗(주)       5
앤써북           3
길벗캠퍼스         3
박영사           3
한국문화사         2
인사이트          2
```
![Top Publishers](eda_images/260105_top_publishers.png)

# 10. 주요 인사이트

- **가격 및 할인:** 도서의 정가 대비 실제 판매가 할인율을 분석했습니다.
- **트렌드:** 월별 도서 출간 추이를 통해 출판 시장의 계절성을 확인했습니다.
- **키워드:** 워드클라우드를 통해 현재 도서 시장의 주요 트렌드 키워드(예: AI, Python 등)를 시각적으로 파악했습니다.
- **출판사:** 주요 출판사의 시장 점유율을 확인했습니다.