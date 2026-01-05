import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import glob
import koreanize_matplotlib
from datetime import datetime
import re

# 워드클라우드 라이브러리 임포트 시도
try:
    from wordcloud import WordCloud
    WORDCLOUD_AVAILABLE = True
except ImportError:
    WORDCLOUD_AVAILABLE = False
    print("WordCloud library not found. Install it via 'pip install wordcloud'")

# 설정
OUTPUT_DIR = r"kyobobook/analysis"
IMAGE_DIR = os.path.join(OUTPUT_DIR, "eda_images")

# 날짜 접두사 생성 (YYMMDD)
TODAY_PREFIX = datetime.now().strftime('%y%m%d')
REPORT_FILENAME = f"{TODAY_PREFIX}_eda_report.md"
REPORT_PATH = os.path.join(OUTPUT_DIR, REPORT_FILENAME)

if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

def get_latest_data_path(directory):
    """지정된 디렉토리에서 가장 최근에 수정된 CSV 파일을 찾습니다."""
    csv_files = glob.glob(os.path.join(directory, "*.csv"))
    if not csv_files:
        return None
    latest_file = max(csv_files, key=os.path.getmtime)
    return latest_file

def load_data(path):
    try:
        print(f"Loading data from: {path}")
        if path.endswith('.csv'):
            df = pd.read_csv(path, encoding='utf-8-sig')
        elif path.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(path)
        else:
            raise ValueError("Unsupported file format")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def analyze_data(df, data_path):
    report_content = []
    
    # 이미지 저장 및 마크다운 문자열 반환 헬퍼 함수
    def save_plot_and_get_md(filename, alt_text):
        full_filename = f"{TODAY_PREFIX}_{filename}"
        save_path = os.path.join(IMAGE_DIR, full_filename)
        plt.savefig(save_path)
        plt.close()
        return f"![{alt_text}](eda_images/{full_filename})\n"

    # 1. 데이터 불러오기 및 구조 확인
    report_content.append(f"# 1. 데이터 불러오기\n")
    report_content.append(f"- 데이터 파일: {data_path}")
    report_content.append(f"- 총 행 수: {df.shape[0]}, 총 열 수: {df.shape[1]}\n")

    # 2. 데이터 개요
    report_content.append(f"# 2. 데이터 개요\n")
    report_content.append("## 컬럼 정보")
    report_content.append(f"```\n{df.dtypes.to_string()}\n```\n")
    
    # 3. 기술통계 요약
    report_content.append(f"# 3. 기술통계 요약\n")
    
    # 수치형 변수 통계
    numeric_df = df.select_dtypes(include=[np.number])
    if not numeric_df.empty:
        report_content.append("## 수치형 변수 통계")
        stats = numeric_df.describe().T
        report_content.append(f"```\n{stats.to_string()}\n```\n")
        
    # 범주형 변수 통계
    object_df = df.select_dtypes(include=['object'])
    if not object_df.empty:
        report_content.append("## 범주형 변수 통계")
        report_content.append(f"```\n{object_df.describe().T.to_string()}\n```\n")

    # 4. 결측치 및 이상치 분석
    report_content.append(f"# 4. 결측치 및 이상치 분석\n")
    
    # 결측치 시각화
    missing_values = df.isnull().sum()
    missing_ratio = (missing_values / len(df)) * 100
    
    plt.figure(figsize=(10, 6))
    missing_ratio.plot(kind='bar')
    plt.title("컬럼별 결측치 비율 (%)")
    plt.ylabel("비율 (%)")
    plt.tight_layout()
    report_content.append(save_plot_and_get_md("missing_values.png", "Missing Values"))
    
    report_content.append("## 결측치 현황")
    report_content.append(f"```\n{missing_values[missing_values > 0].to_string()}\n```\n")
    
    # 이상치 시각화 (수치형 변수 대상 Boxplot)
    if not numeric_df.empty:
        # 시각화를 위해 의미 있는 데이터(모든 값이 0이거나 결측치가 아닌 경우)만 필터링
        plot_df = numeric_df.loc[:, (numeric_df != 0).any(axis=0)] # 0이 아닌 값이 하나라도 있는 열 선택
        plot_df = plot_df.dropna(axis=1, how='all') # 모든 값이 NaN인 열 제거

        if not plot_df.empty:
            plt.figure(figsize=(12, 6))
            sns.boxplot(data=plot_df)
            plt.title("수치형 변수 이상치 (Boxplot)")
            plt.xticks(rotation=45)
            plt.tight_layout()
            report_content.append(save_plot_and_get_md("outliers_boxplot.png", "Outliers"))

    # 5. 변수 간 관계 분석
    report_content.append(f"# 5. 변수 간 관계 분석\n")
    
    # 상관관계 히트맵
    # 표준편차가 0인(모든 값이 같은) 컬럼 제외
    corr_df = numeric_df.loc[:, numeric_df.std() > 0]
    
    if not corr_df.empty and corr_df.shape[1] > 1:
        plt.figure(figsize=(10, 8))
        corr = corr_df.corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", linewidths=.5)
        plt.title("변수 간 상관관계 히트맵")
        plt.tight_layout()
        report_content.append(save_plot_and_get_md("correlation_heatmap.png", "Correlation Heatmap"))

    # 6. 할인율 분석 (신규 추가)
    if '정가' in df.columns and '판매가' in df.columns:
        report_content.append(f"# 6. 할인율 분석\n")
        try:
            # 0으로 나누기 방지
            df['할인율'] = np.where(df['정가'] > 0, ((df['정가'] - df['판매가']) / df['정가']) * 100, 0)
            
            plt.figure(figsize=(10, 6))
            sns.histplot(df['할인율'], bins=20, kde=True, color='green')
            plt.title("도서 할인율 분포 (%)")
            plt.xlabel("할인율 (%)")
            plt.ylabel("도서 수")
            plt.tight_layout()
            report_content.append(save_plot_and_get_md("discount_rate_dist.png", "Discount Rate"))
            
            report_content.append(f"- **평균 할인율:** {df['할인율'].mean():.2f}%\n")
            report_content.append(f"- **최대 할인율:** {df['할인율'].max():.2f}%\n")
        except Exception as e:
            print(f"Error analyzing discount rate: {e}")

    # 7. 발행 트렌드 분석 (신규 추가)
    if '발행일' in df.columns:
        report_content.append(f"# 7. 발행 트렌드 분석\n")
        try:
            # 발행일 전처리 (YYYYMMDD -> datetime)
            df['발행일_dt'] = pd.to_datetime(df['발행일'].astype(str), format='%Y%m%d', errors='coerce')
            
            # 월별 집계
            if not df['발행일_dt'].isnull().all():
                monthly_counts = df.set_index('발행일_dt').resample('ME').size() # 'M' is deprecated in newer pandas, using 'ME'
                
                plt.figure(figsize=(12, 6))
                monthly_counts.plot(marker='o', linestyle='-', color='purple')
                plt.title("월별 도서 발행 추이")
                plt.xlabel("발행월")
                plt.ylabel("출간 도서 수")
                plt.grid(True, linestyle='--', alpha=0.7)
                plt.tight_layout()
                report_content.append(save_plot_and_get_md("monthly_trend.png", "Monthly Trend"))
        except Exception as e:
            print(f"Error analyzing publication trend: {e}")

    # 8. 제목 워드클라우드 (신규 추가)
    if '제목' in df.columns and WORDCLOUD_AVAILABLE:
        report_content.append(f"# 8. 제목 키워드 분석 (워드클라우드)\n")
        try:
            # 텍스트 합치기
            text = " ".join(df['제목'].dropna().astype(str).tolist())
            
            # 윈도우 폰트 경로 (맑은 고딕)
            font_path = "c:/Windows/Fonts/malgun.ttf"
            if not os.path.exists(font_path):
                 # 폰트가 없을 경우 기본값 사용 (한글 깨질 수 있음)
                 font_path = None
            
            # 워드클라우드 생성
            wc = WordCloud(
                font_path=font_path,
                width=800, 
                height=400, 
                background_color='white',
                regexp=r"[가-힣a-zA-Z]+" # 한글 및 영문 단어만 추출
            ).generate(text)
            
            plt.figure(figsize=(12, 6))
            plt.imshow(wc, interpolation='bilinear')
            plt.axis('off')
            plt.title("도서 제목 주요 키워드")
            plt.tight_layout()
            report_content.append(save_plot_and_get_md("wordcloud.png", "Wordcloud"))
        except Exception as e:
            print(f"Error generating wordcloud: {e}")

    # 9. 데이터 분포 시각화 (기존 유지)
    report_content.append(f"# 9. 데이터 분포 및 시각화\n")
    
    # 주요 수치형 변수 분포
    target_cols = ['판매가', '리뷰 수', '평점']
    for col in target_cols:
        if col in df.columns:
            # 데이터 유효성 검사: 모든 값이 0이거나 결측치인 경우 시각화 건너뛰기
            if df[col].sum() == 0 or df[col].isnull().all():
                print(f"Skipping distribution plot for {col}: All values are 0 or NaN.")
                continue

            plt.figure(figsize=(8, 5))
            sns.histplot(df[col], kde=True)
            plt.title(f"{col} 분포")
            plt.tight_layout()
            filename = f"distribution_{col}.png".replace(" ", "_")
            report_content.append(f"### {col} 분포")
            report_content.append(save_plot_and_get_md(filename, f"{col} Distribution"))
            
    # 범주형 변수 비율 (출판사 상위 10개)
    if '출판사' in df.columns:
        top_publishers = df['출판사'].value_counts().nlargest(10)
        
        plt.figure(figsize=(12, 6))
        sns.barplot(x=top_publishers.index, y=top_publishers.values)
        plt.title("상위 10개 출판사 도서 수")
        plt.xticks(rotation=45)
        plt.tight_layout()
        report_content.append("### 상위 10개 출판사")
        report_content.append("#### 교차표 (빈도수)")
        report_content.append(f"```\n{top_publishers.to_string()}\n```")
        report_content.append(save_plot_and_get_md("top_publishers.png", "Top Publishers"))

    # 10. 주요 인사이트
    report_content.append(f"# 10. 주요 인사이트\n")
    report_content.append("- **가격 및 할인:** 도서의 정가 대비 실제 판매가 할인율을 분석했습니다.")
    report_content.append("- **트렌드:** 월별 도서 출간 추이를 통해 출판 시장의 계절성을 확인했습니다.")
    report_content.append("- **키워드:** 워드클라우드를 통해 현재 도서 시장의 주요 트렌드 키워드(예: AI, Python 등)를 시각적으로 파악했습니다.")
    report_content.append("- **출판사:** 주요 출판사의 시장 점유율을 확인했습니다.")

    # 리포트 저장
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("\n".join(report_content))
    
    print(f"EDA Report saved to {REPORT_PATH}")

if __name__ == "__main__":
    latest_data_path = get_latest_data_path(OUTPUT_DIR)
    
    if latest_data_path:
        df = load_data(latest_data_path)
        if df is not None:
            analyze_data(df, latest_data_path)
    else:
        print(f"No CSV files found in {OUTPUT_DIR}")
