import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import koreanize_matplotlib
from wordcloud import WordCloud
from loguru import logger
import glob
import os
import re

def get_latest_csv(dir_path):
    # 새로운 패턴 우선 검색
    files = glob.glob(os.path.join(dir_path, "*_aladin_books.csv"))
    if not files:
        # 구 패턴 호환
        files = glob.glob(os.path.join(dir_path, "aladin_books_*.csv"))
        if not files:
            return None
    return max(files, key=os.path.getctime)

def clean_number(value):
    if isinstance(value, str):
        value = re.sub(r'[^\d]', '', value)
        if not value:
            return 0
    return int(value)

def preprocess_data(df):
    logger.info("Preprocessing data...")
    
    numeric_cols = ['price', 'original_price', 'sales_index', 'review_count']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_number)
            
    if 'price' in df.columns and 'original_price' in df.columns:
        df['discount_rate'] = df.apply(lambda x: ((x['original_price'] - x['price']) / x['original_price'] * 100) if x['original_price'] > 0 else 0, axis=1)
        df['discount_rate'] = df['discount_rate'].round(1)

    def parse_date(date_str):
        if not isinstance(date_str, str):
            return pd.NaT
        try:
            nums = re.findall(r'\d+', date_str)
            if len(nums) >= 2:
                year = int(nums[0])
                month = int(nums[1])
                return pd.Timestamp(year=year, month=month, day=1)
            return pd.NaT
        except:
            return pd.NaT

    if 'pub_date' in df.columns:
        df['pub_date_dt'] = df['pub_date'].apply(parse_date)
        df['pub_year'] = df['pub_date_dt'].dt.year
        df['pub_month'] = df['pub_date_dt'].dt.month
        df['pub_year'] = df['pub_year'].fillna(0).astype(int)
        df['pub_month'] = df['pub_month'].fillna(0).astype(int)

    return df

def create_visualizations(df, output_dir, time_prefix):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    logger.info("Generating visualizations...")
    
    # 1. 가격 분포
    plt.figure(figsize=(10, 6))
    plt.hist(df['price'], bins=30, edgecolor='black', alpha=0.7)
    plt.title("도서 가격 분포")
    plt.xlabel("가격 (원)")
    plt.ylabel("도서 수")
    plt.grid(True, alpha=0.3)
    plt.savefig(os.path.join(output_dir, f"{time_prefix}_price_dist.png"))
    plt.close()
    
    # 2. 상위 20개 출판사
    top_publishers = df['publisher'].value_counts().head(20)
    plt.figure(figsize=(12, 8))
    sns.barplot(x=top_publishers.values, y=top_publishers.index)
    plt.title("상위 20개 출판사 출간 수")
    plt.xlabel("출간 수")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"{time_prefix}_top_publishers.png"))
    plt.close()
    
    # 3. 상위 20명 저자
    top_authors = df['author'].value_counts().head(20)
    plt.figure(figsize=(12, 8))
    sns.barplot(x=top_authors.values, y=top_authors.index)
    plt.title("상위 20명 저자 출간 수")
    plt.xlabel("출간 수")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"{time_prefix}_top_authors.png"))
    plt.close()
    
    # 4. 연도별 발행 트렌드
    if 'pub_year' in df.columns:
        yearly_counts = df[df['pub_year'] > 2000]['pub_year'].value_counts().sort_index()
        plt.figure(figsize=(10, 6))
        plt.plot(yearly_counts.index, yearly_counts.values, marker='o', linestyle='-')
        plt.title("연도별 도서 출간 트렌드 (2000년 이후)")
        plt.xlabel("연도")
        plt.ylabel("출간 수")
        plt.grid(True)
        plt.savefig(os.path.join(output_dir, f"{time_prefix}_yearly_trend.png"))
        plt.close()
        
    # 5. 월별 발행 빈도
    if 'pub_month' in df.columns:
        monthly_counts = df[df['pub_month'] > 0]['pub_month'].value_counts().sort_index()
        plt.figure(figsize=(10, 6))
        sns.barplot(x=monthly_counts.index, y=monthly_counts.values)
        plt.title("월별 도서 출간 빈도")
        plt.xlabel("월")
        plt.ylabel("출간 수")
        plt.savefig(os.path.join(output_dir, f"{time_prefix}_monthly_trend.png"))
        plt.close()

    # 6. 워드클라우드
    text = " ".join(df['title'].astype(str))
    font_path = "C:/Windows/Fonts/malgun.ttf"
    try:
        wc = WordCloud(font_path=font_path, background_color="white", width=800, height=600).generate(text)
        plt.figure(figsize=(10, 8))
        plt.imshow(wc, interpolation="bilinear")
        plt.axis("off")
        plt.title("도서 제목 워드클라우드")
        plt.savefig(os.path.join(output_dir, f"{time_prefix}_wordcloud.png"))
        plt.close()
    except Exception as e:
        logger.error(f"WordCloud generation failed: {e}")

    # 7. 상관 관계 히트맵
    plt.figure(figsize=(8, 6))
    corr_cols = ['price', 'sales_index', 'review_count', 'discount_rate']
    corr = df[corr_cols].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5)
    plt.title("주요 변수 간 상관 관계")
    plt.savefig(os.path.join(output_dir, f"{time_prefix}_correlation_heatmap.png"))
    plt.close()

    # 8. 판매지수 vs 리뷰 수
    plt.figure(figsize=(10, 6))
    plt.scatter(df['sales_index'], df['review_count'], alpha=0.5)
    plt.title("판매지수와 리뷰 수의 관계")
    plt.xlabel("판매지수")
    plt.ylabel("리뷰 수")
    plt.grid(True, alpha=0.3)
    plt.savefig(os.path.join(output_dir, f"{time_prefix}_sales_review_dist.png"))
    plt.close()

def generate_report(df, output_path, time_prefix):
    logger.info(f"Writing detailed report to {output_path}...")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# 알라딘 도서 데이터 심층 분석 보고서\n\n")
        
        f.write("## 1. 개요\n")
        f.write(f"- **분석 일시**: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"- **총 도서 수**: {len(df):,}권\n")
        f.write(f"- **데이터 소스**: 알라딘 컴퓨터/모바일 분야\n\n")
        
        f.write("## 2. 기초 통계 분석\n")
        f.write("### 2.1 주요 지표 기술 통계\n")
        summary = df[['price', 'sales_index', 'review_count', 'discount_rate']].describe().round(2)
        f.write(summary.to_markdown())
        f.write("\n\n")
        
        f.write("### 2.2 범주형 데이터 요약\n")
        f.write(f"- **전체 출판사 수**: {df['publisher'].nunique():,}개\n")
        f.write(f"- **전체 저자 수**: {df['author'].nunique():,}명\n")
        f.write(f"- **가장 많이 등장한 출판사**: {df['publisher'].mode()[0]} ({df['publisher'].value_counts().iloc[0]}권)\n\n")

        f.write("## 3. 탐색적 데이터 분석 (EDA) 시각화\n")
        f.write("### 3.1 가격 및 판매 분포\n")
        f.write(f"![가격 분포](images/{time_prefix}_price_dist.png)\n")
        f.write("- 도서의 가격대 형성을 확인할 수 있습니다.\n\n")
        
        f.write("### 3.2 주요 플레이어 (출판사/저자)\n")
        f.write(f"![상위 출판사](images/{time_prefix}_top_publishers.png)\n")
        f.write(f"![상위 저자](images/{time_prefix}_top_authors.png)\n\n")
        
        f.write("### 3.3 시계열 트렌드\n")
        f.write(f"![연도별 트렌드](images/{time_prefix}_yearly_trend.png)\n")
        f.write(f"![월별 트렌드](images/{time_prefix}_monthly_trend.png)\n\n")
        
        f.write("### 3.4 텍스트 및 상관관계 분석\n")
        f.write(f"![워드클라우드](images/{time_prefix}_wordcloud.png)\n")
        f.write(f"![상관 관계](images/{time_prefix}_correlation_heatmap.png)\n")
        f.write(f"![판매지수 vs 리뷰](images/{time_prefix}_sales_review_dist.png)\n\n")

        f.write("## 4. 심층 분석 (Cross-Tab & Pivot)\n")
        
        f.write("### 4.1 연도별 평균 가격 및 출간 수 (최근 10년)\n")
        recent_years = df['pub_year'].max()
        yearly_stats = df[df['pub_year'] >= recent_years - 10].groupby('pub_year').agg({
            'price': 'mean',
            'title': 'count',
            'sales_index': 'mean'
        }).rename(columns={'price': '평균 가격', 'title': '출간 수', 'sales_index': '평균 판매지수'})
        yearly_stats['평균 가격'] = yearly_stats['평균 가격'].astype(int).apply(lambda x: f"{x:,}원")
        yearly_stats['평균 판매지수'] = yearly_stats['평균 판매지수'].astype(int).apply(lambda x: f"{x:,}")
        f.write(yearly_stats.sort_index(ascending=False).to_markdown())
        f.write("\n\n")

        f.write("### 4.2 상위 10개 출판사 상세 분석\n")
        top_pub_stats = df.groupby('publisher').agg({
            'price': 'mean',
            'title': 'count',
            'sales_index': 'mean',
            'review_count': 'mean'
        }).sort_values('title', ascending=False).head(10)
        
        top_pub_stats.columns = ['평균 가격', '출간 수', '평균 판매지수', '평균 리뷰 수']
        top_pub_stats['평균 가격'] = top_pub_stats['평균 가격'].astype(int).apply(lambda x: f"{x:,}원")
        top_pub_stats['평균 판매지수'] = top_pub_stats['평균 판매지수'].astype(int).apply(lambda x: f"{x:,}")
        top_pub_stats['평균 리뷰 수'] = top_pub_stats['평균 리뷰 수'].round(1)
        f.write(top_pub_stats.to_markdown())
        f.write("\n\n")

        f.write("### 4.3 가격대별 분포\n")
        bins = [0, 15000, 25000, 35000, 50000, 1000000]
        labels = ['1.5만원 미만', '1.5~2.5만원', '2.5~3.5만원', '3.5~5만원', '5만원 이상']
        df['price_range'] = pd.cut(df['price'], bins=bins, labels=labels, right=False)
        
        price_stats = df.groupby('price_range', observed=False).agg({
            'title': 'count',
            'sales_index': 'mean'
        }).rename(columns={'title': '도서 수', 'sales_index': '평균 판매지수'})
        price_stats['평균 판매지수'] = price_stats['평균 판매지수'].fillna(0).astype(int).apply(lambda x: f"{x:,}")
        f.write(price_stats.to_markdown())
        f.write("\n\n")

        f.write("## 5. 데이터 인사이트\n")
        max_price_book = df.loc[df['price'].idxmax()]
        max_sales_book = df.loc[df['sales_index'].idxmax()]
        
        f.write(f"1. **가격 분석**: 전체 도서의 평균 가격은 **{int(df['price'].mean()):,}원**입니다. 가장 비싼 책은 '**{max_price_book['title']}**'로 **{max_price_book['price']:,}원**에 판매되고 있습니다.\n")
        f.write(f"2. **베스트셀러**: 판매지수가 가장 높은 도서는 '**{max_sales_book['title']}**' (판매지수: {max_sales_book['sales_index']:,}) 입니다.\n")
        f.write(f"3. **출판 트렌드**: '**{top_pub_stats.index[0]}**' 출판사가 가장 많은 도서를 출간하며 시장 점유율 1위를 차지하고 있습니다.\n")
        f.write(f"4. **가격대 선호**: '**{price_stats['도서 수'].idxmax()}**' 구간에 가장 많은 도서가 포진해 있어, 해당 가격대가 대중적인 시장 가격임을 시사합니다.\n")
        
        if df['review_count'].max() > 0:
            max_review_book = df.loc[df['review_count'].idxmax()]
            f.write(f"5. **리뷰 왕**: 가장 많은 리뷰를 보유한 도서는 '**{max_review_book['title']}**' (리뷰 {max_review_book['review_count']}개) 입니다.\n")

def main():
    base_dir = "analysis"  # 데이터와 결과물이 저장될 폴더
    csv_file = get_latest_csv(base_dir)
    
    if not csv_file:
        logger.error("CSV file not found.")
        return
        
    logger.info(f"Loading data from {csv_file}...")
    df = pd.read_csv(csv_file)
    
    df = preprocess_data(df)
    
    output_dir = os.path.join(base_dir, "images")
    
    # YYMMDD_HHMMSS 형식으로 타임스탬프 생성
    time_prefix = pd.Timestamp.now().strftime('%y%m%d_%H%M%S')
    
    create_visualizations(df, output_dir, time_prefix)
    
    # 보고서 파일명에도 동일한 타임스탬프 적용
    report_filename = f"{time_prefix}_aladin_analysis_result.md"
    report_path = os.path.join(base_dir, report_filename)
    
    generate_report(df, report_path, time_prefix)
    
    logger.info("Detailed analysis completed successfully.")

if __name__ == "__main__":
    main()
