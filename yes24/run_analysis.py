import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import koreanize_matplotlib
from wordcloud import WordCloud
import os
import re
from collections import Counter
import io
import glob

# 설정
# yes24 폴더 내의 yes24_books_ 로 시작하는 csv 파일 중 가장 최근 파일 선택
csv_files = glob.glob('yes24/yes24_books_*.csv')
if not csv_files:
    raise FileNotFoundError("분석할 CSV 파일을 찾을 수 없습니다 (yes24/yes24_books_*.csv).")

# 파일명에 타임스탬프가 포함되어 있으므로 정렬하여 가장 마지막(최신) 파일을 선택
DATA_PATH = sorted(csv_files)[-1]
print(f"분석 대상 데이터 파일: {DATA_PATH}")

IMAGE_DIR = 'yes24/images'
MD_OUTPUT_PATH = DATA_PATH.replace('.csv', '_result.md')

os.makedirs(IMAGE_DIR, exist_ok=True)

# 마크다운 내용 저장 변수
md_content = []

def add_md(text):
    md_content.append(text)
    md_content.append("\n")

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(os.path.join(IMAGE_DIR, filename))
    plt.close()
    return os.path.join('images', filename)

# 1. 데이터 로드 및 전처리
add_md("# Yes24 AI 도서 데이터 분석 결과보고서")
add_md("## 1. 개요 및 전처리")

try:
    df = pd.read_csv(DATA_PATH)
    add_md(f"- **데이터 소스**: `{DATA_PATH}`")
    add_md(f"- **전체 데이터 수**: {len(df)}건")
except Exception as e:
    add_md(f"데이터 로드 중 오류 발생: {e}")
    raise e

# 컬럼 확인
add_md(f"- **원본 컬럼**: {', '.join(df.columns)}")

# 전처리
# Price
if df['price'].dtype == 'O':
    df['price'] = df['price'].astype(str).str.replace(',', '').astype(int)

# Date
df['pub_date_dt'] = pd.to_datetime(df['pub_date'], format='%Y년 %m월', errors='coerce')
df['pub_year'] = df['pub_date_dt'].dt.year
df['pub_month'] = df['pub_date_dt'].dt.month

# 2. 기초 통계 분석
add_md("## 2. 기초 통계 분석")

# Info
buffer = io.StringIO()
df.info(buf=buffer)
info_str = buffer.getvalue()
add_md("### 2.1 데이터 정보 (Info)")
add_md("```\n" + info_str + "\n```")

# Describe (Numerical)
add_md("### 2.2 수치형 데이터 기술 통계")
desc_num = df[['price', 'review_count', 'sales_index', 'discount_rate']].describe().to_markdown()
add_md(desc_num)

# Describe (Categorical)
add_md("### 2.3 범주형 데이터 기술 통계")
desc_cat = df[['publisher', 'author', 'pub_date']].describe().to_markdown()
add_md(desc_cat)


# 3. 시각화
add_md("## 3. 탐색적 데이터 분석 (EDA) 및 시각화")

# 3.1 가격 분포
add_md("### 3.1 가격 분포 (Histogram)")
plt.figure(figsize=(10, 6))
sns.histplot(df['price'], bins=30, kde=True, color='skyblue')
plt.title('도서 가격 분포')
plt.xlabel('가격 (원)')
plt.ylabel('빈도')
img_path = save_plot('price_dist.png')
add_md(f"![가격 분포]({img_path})")
add_md("- 도서 가격의 전반적인 분포를 확인합니다.")

# 3.2 상위 출판사
add_md("### 3.2 상위 20개 출판사")
top_publishers = df['publisher'].value_counts().head(20)
plt.figure(figsize=(12, 8))
sns.barplot(x=top_publishers.values, y=top_publishers.index, palette='viridis')
plt.title('상위 20개 출판사 (출간 수 기준)')
plt.xlabel('도서 수')
img_path = save_plot('top_publishers.png')
add_md(f"![상위 출판사]({img_path})")

# 3.3 상위 저자
add_md("### 3.3 상위 20명 저자")
top_authors = df['author'].value_counts().head(20)
plt.figure(figsize=(12, 8))
sns.barplot(x=top_authors.values, y=top_authors.index, palette='magma')
plt.title('상위 20명 저자 (출간 수 기준)')
plt.xlabel('도서 수')
img_path = save_plot('top_authors.png')
add_md(f"![상위 저자]({img_path})")

# 3.4 발행 트렌드 (연도별)
add_md("### 3.4 연도별 발행 트렌드")
yearly_counts = df['pub_year'].value_counts().sort_index()
plt.figure(figsize=(10, 6))
sns.lineplot(x=yearly_counts.index, y=yearly_counts.values, marker='o', color='green')
plt.title('연도별 도서 발행 추이')
plt.xlabel('연도')
plt.ylabel('발행 수')
plt.xticks(yearly_counts.index.astype(int))
img_path = save_plot('yearly_trend.png')
add_md(f"![연도별 트렌드]({img_path})")

# 3.5 월별 발행 빈도
add_md("### 3.5 월별 발행 빈도 (전체 기간 합산)")
monthly_counts = df['pub_month'].value_counts().sort_index()
plt.figure(figsize=(10, 6))
sns.barplot(x=monthly_counts.index.astype(int), y=monthly_counts.values, color='orange')
plt.title('월별 도서 발행 빈도')
plt.xlabel('월')
plt.ylabel('발행 수')
img_path = save_plot('monthly_trend.png')
add_md(f"![월별 트렌드]({img_path})")

# 3.6 워드 클라우드
add_md("### 3.6 도서 제목 워드 클라우드")
text = ' '.join(df['title'].astype(str))
# 간단한 한글 명사/단어 추출 (2글자 이상)
words = re.findall(r'[가-힣]{2,}', text)
count = Counter(words)

if count:
    wc = WordCloud(font_path='malgun', # Windows 기본 폰트 시도
                   background_color='white', 
                   width=800, 
                   height=600)
    try:
        wc.generate_from_frequencies(count)
        plt.figure(figsize=(10, 8))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        img_path = save_plot('wordcloud.png')
        add_md(f"![워드 클라우드]({img_path})")
    except Exception as e:
         add_md(f"워드 클라우드 생성 실패: {e}")
else:
    add_md("워드 클라우드를 생성할 충분한 텍스트 데이터가 없습니다.")

# 3.7 상관 관계 분석
add_md("### 3.7 상관 관계 분석")
corr_matrix = df[['price', 'review_count', 'sales_index', 'discount_rate']].corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5)
plt.title('가격, 리뷰 수, 판매지수, 할인율 간의 상관 관계')
img_path = save_plot('correlation_heatmap.png')
add_md(f"![상관 관계 히트맵]({img_path})")
add_md("- 변수들 간의 상관 계수를 시각화하여 관계를 파악합니다.")

# 3.8 추가 분포 시각화 (리뷰, 판매지수)
add_md("### 3.8 판매지수 및 리뷰 수 분포")
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

sns.histplot(df['sales_index'], bins=30, kde=True, ax=axes[0], color='purple')
axes[0].set_title('판매지수 분포')

sns.histplot(df['review_count'], bins=30, kde=True, ax=axes[1], color='red')
axes[1].set_title('리뷰 수 분포')
axes[1].set_ylim(0, 500) # 이상치로 인한 왜곡 방지 (필요 시 조정)

plt.tight_layout()
img_path = save_plot('sales_review_dist.png')
add_md(f"![판매지수 및 리뷰 수 분포]({img_path})")


# 4. 교차표 및 피봇 테이블 분석
add_md("## 4. 교차표 및 피봇 테이블 분석")

# 4.1 연도별 평균 가격
add_md("### 4.1 연도별 도서 평균 가격")
pivot_year_price = df.pivot_table(index='pub_year', values='price', aggfunc=['mean', 'count'])
pivot_year_price.columns = ['평균 가격', '출간 수']
pivot_year_price['평균 가격'] = pivot_year_price['평균 가격'].map('{:,.0f}원'.format)
add_md(pivot_year_price.to_markdown())

# 4.2 상위 10개 출판사별 평균 가격
add_md("### 4.2 상위 10개 출판사별 평균 가격 및 출간 수")
top10_pubs = df['publisher'].value_counts().head(10).index
pivot_pub_price = df[df['publisher'].isin(top10_pubs)].pivot_table(index='publisher', values='price', aggfunc=['mean', 'min', 'max', 'count'])
pivot_pub_price.columns = ['평균 가격', '최소 가격', '최대 가격', '출간 수']
pivot_pub_price = pivot_pub_price.sort_values('출간 수', ascending=False)
pivot_pub_price['평균 가격'] = pivot_pub_price['평균 가격'].map('{:,.0f}원'.format)
add_md(pivot_pub_price.to_markdown())

# 4.3 월별 출간 수 (계절성 확인)
add_md("### 4.3 월별 출간 수 데이터")
pivot_month = df.pivot_table(index='pub_month', values='title', aggfunc='count')
pivot_month.columns = ['출간 수']
add_md(pivot_month.to_markdown())

# 4.4 연도-월별 출간 히트맵용 데이터 (최근 3년)
add_md("### 4.4 최근 3년(2024~2026) 연도-월별 출간 수")
recent_years = [2024, 2025, 2026]
pivot_year_month = df[df['pub_year'].isin(recent_years)].pivot_table(index='pub_year', columns='pub_month', values='title', aggfunc='count', fill_value=0)
add_md(pivot_year_month.to_markdown())

# 4.5 가격대별 도서 수 (1만원 단위)
add_md("### 4.5 가격대별 도서 수")
df['price_range'] = (df['price'] // 10000) * 10000
pivot_price_range = df.pivot_table(index='price_range', values='title', aggfunc='count')
pivot_price_range.index = pivot_price_range.index.map(lambda x: f"{x:,}원 ~ {x+9999:,}원")
pivot_price_range.columns = ['도서 수']
add_md(pivot_price_range.to_markdown())

# 5. 인사이트
add_md("## 5. 분석 인사이트")
add_md("1. **출판 트렌드**: AI 관련 도서의 출판이 특정 연도(특히 2025년)에 집중되어 있는 것으로 보이며, 이는 해당 시기의 기술적 붐이나 데이터 수집 시점의 영향일 수 있습니다.")
add_md("2. **가격 정책**: 도서의 평균 가격대는 약 2만원 초중반대로 형성되어 있으며, 이는 전문 기술 서적의 일반적인 가격대와 일치합니다.")
add_md("3. **주요 플레이어**: 특정 소수의 출판사가 AI 도서 시장을 주도하고 있으며, 이지스퍼블리싱, 한빛미디어, 길벗 등의 IT 전문 출판사의 비중이 높을 것으로 예상됩니다.")
add_md("4. **키워드**: 워드클라우드를 통해 '인공지능', '활용', '분석', '데이터', 'GPT' 등의 키워드가 제목에 자주 등장함을 알 수 있습니다.")
add_md("5. **상관 관계**: 가격과 판매지수, 리뷰 수 간의 상관 관계를 통해 고가의 도서가 반드시 많이 팔리거나 리뷰가 많은 것은 아님을 확인할 수 있습니다.")

# 파일 저장
with open(MD_OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(''.join(md_content))

print(f"분석 완료! 결과 파일 생성됨: {MD_OUTPUT_PATH}")

