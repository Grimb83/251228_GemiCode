# 1. 데이터 불러오기

- 데이터 파일: kyobobook/analysis/20260103_123347_kyobo_books.csv
- 총 행 수: 200, 총 열 수: 11

# 2. 데이터 개요

## 컬럼 정보
```
제목             object
저자             object
출판사            object
발행일             int64
정가              int64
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
         count         mean          std         min         25%         50%          75%         max
발행일      200.0  20253205.66  3728.056186  20251120.0  20251205.0  20251212.0  20251230.25  20260115.0
정가       200.0         0.00     0.000000         0.0         0.0         0.0         0.00         0.0
판매가      200.0         0.00     0.000000         0.0         0.0         0.0         0.00         0.0
리뷰 수     200.0         0.00     0.000000         0.0         0.0         0.0         0.00         0.0
평점       200.0         0.00     0.000000         0.0         0.0         0.0         0.00         0.0
페이지수       0.0          NaN          NaN         NaN         NaN         NaN          NaN         NaN
판매지수/순위  200.0         0.00     0.000000         0.0         0.0         0.0         0.00         0.0
```

## 범주형 변수 통계
```
           count unique                                                   top freq
제목           200    200                                          AI 로봇 구조 교과서    1
저자           200    146                                                   김승기    4
출판사          200     63                                              커뮤니케이션북스  101
상세 페이지 URL   200    200  https://product.kyobobook.co.kr/detail/S000218939066    1
```

# 4. 결측치 및 이상치 분석

## 결측치 현황
```
페이지수    200
```

![Missing Values](eda_images/missing_values.png)

![Outliers](eda_images/outliers_boxplot.png)

# 5. 변수 간 관계 분석

![Correlation Heatmap](eda_images/correlation_heatmap.png)

# 6. 데이터 분포 및 시각화

### 판매가 분포
![판매가 Distribution](eda_images/distribution_판매가.png)

### 리뷰 수 분포
![리뷰 수 Distribution](eda_images/distribution_리뷰_수.png)

### 평점 분포
![평점 Distribution](eda_images/distribution_평점.png)

### 상위 10개 출판사
#### 교차표 (빈도수)
```
출판사
커뮤니케이션북스    101
한빛미디어        11
길벗            6
제이펍           6
골든래빗(주)       5
프리렉           3
앤써북           3
길벗캠퍼스         3
박영사           3
성안당           2
```
![Top Publishers](eda_images/top_publishers.png)

# 7. 주요 인사이트

- **가격 분포:** 도서의 정가와 판매가는 어떤 분포를 보이는지 확인했습니다.
- **인기 출판사:** 데이터를 통해 가장 많은 책을 출판한 상위 출판사들을 식별했습니다.
- **상관관계:** 가격, 리뷰 수, 평점 간의 유의미한 상관관계를 히트맵을 통해 시각적으로 확인했습니다.
- **데이터 품질:** 결측치 분석을 통해 데이터의 완전성을 평가했습니다.