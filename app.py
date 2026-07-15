import streamlit as st
import pandas as pd

# 自作モジュールのインポート
from src.data_loader import load_csv_files
from src.data_processor import clean_data, create_loneliness_score, create_isolation_score
from src.analyzer import calculate_summary_by_year, calculate_by_attribute
from src.visualizer import plot_time_series, plot_bar_chart
from src.proposal_generator import generate_proposal

# ページ設定
st.set_page_config(
    page_title="孤独・孤立データ分析ポートフォリオ",
    page_icon="📊",
    layout="wide"
)

# タイトル
st.title("孤独・孤立データ分析ポートフォリオ")
st.markdown("---")

# サイドバー
st.sidebar.header("ナビゲーション")
page = st.sidebar.radio(
    "ページを選択",
    ["ホーム", "データ分析", "可視化", "政策提言", "データソース"]
)

# データ読み込み（キャッシュ）
@st.cache_data
def load_data():
    """CSVデータを読み込み、前処理まで行う"""
    try:
        df = load_csv_files()
        df = clean_data(df)
        df = create_loneliness_score(df)
        df = create_isolation_score(df)
        return df
    except FileNotFoundError:
        return None

df = load_data()

# ホームページ
if page == "ホーム":
    st.header("プロジェクト概要")
    st.markdown("""
    このポートフォリオは、データ駆動型アプローチによる孤独・孤立対策の分析と政策提言を目的としています。
    
    ## 目的
    - 孤独・孤立の現状をデータで可視化
    - リスク因子を特定
    - データに基づく政策提言
    - 公共コンサルタントとしてのスキルを証明
    
    ## 技術スタック
    - Python
    - Streamlit
    - pandas
    - plotly
    """)
    
    st.markdown("---")
    st.header("プロフィール")
    st.markdown("""
    **青木 正人**
    
    データエンジニアリング・AIスキルを活かして、孤独や生きづらさを抱える人を救う仕組みをつくりたいと考えています。
    
    ## スキルセット
    - データエンジニアリング: Informatica, Python(pandas), BigQuery, dbt, Streamlit, BigQuery ML, AWS
    - インフラ: Linux, Docker, Ansible, シェルスクリプト
    - ビジネススキル: 営業・教育部門経験、非エンジニアとの要件すり合わせ
    - 強み: 技術と業務の橋渡し、曖昧な指示をシステム仕様へ翻訳
    """)

# データ分析ページ
elif page == "データ分析":
    st.header("データ分析")
    st.markdown("データ収集・前処理・分析のプロセスを表示します")
    
    if df is None:
        st.warning("データファイルが見つかりません。data/raw/ ディレクトリにCSVファイルを配置してください。")
    else:
        st.subheader("読み込んだデータ")
        st.dataframe(df.head())
        
        st.subheader("データ前処理")
        st.markdown("""
        - データクレンジング
        - 欠損値処理
        - データ型変換
        - 特徴量エンジニアリング（孤独感スコア、孤立スコア）
        """)
        
        # 年度別サマリー
        summary = calculate_summary_by_year(df)
        if not summary.empty:
            st.subheader("年度別サマリー")
            st.dataframe(summary)

# 可視化ページ
elif page == "可視化":
    st.header("データ可視化")
    st.markdown("分析結果の可視化を表示します")
    
    if df is None:
        st.warning("データファイルが見つかりません。data/raw/ ディレクトリにCSVファイルを配置してください。")
    else:
        summary = calculate_summary_by_year(df)
        
        if not summary.empty:
            # 折れ線グラフ
            st.subheader("孤独感スコアの推移")
            fig = plot_time_series(summary, "調査年", "孤独感スコア", "孤独感スコアの推移")
            st.plotly_chart(fig, use_container_width=True)
            
            # 棒グラフ
            st.subheader("孤立スコアの推移")
            fig = plot_bar_chart(summary, "調査年", "孤立スコア", "孤立スコアの推移")
            st.plotly_chart(fig, use_container_width=True)
        
        # 属性別分析（年齢があれば）
        age_cols = [col for col in df.columns if "年齢" in col]
        if age_cols:
            selected_attr = st.selectbox("属性を選択", age_cols)
            attr_summary = calculate_by_attribute(df, selected_attr)
            if not attr_summary.empty:
                st.subheader(f"{selected_attr}別の孤独感スコア")
                fig = plot_bar_chart(attr_summary, "調査年", "孤独感スコア", f"{selected_attr}別の孤独感スコア", selected_attr)
                st.plotly_chart(fig, use_container_width=True)

# 政策提言ページ
elif page == "政策提言":
    st.header("政策提言")
    st.markdown("データに基づく政策提言を表示します")
    
    if df is None:
        st.warning("データファイルが見つかりません。data/raw/ ディレクトリにCSVファイルを配置してください。")
    else:
        summary = calculate_summary_by_year(df)
        age_cols = [col for col in df.columns if "年齢" in col]
        attr_summary = calculate_by_attribute(df, age_cols[0]) if age_cols else None
        
        proposals = generate_proposal(summary, attr_summary)
        
        for proposal in proposals:
            with st.expander(f"{proposal['優先度']}：{proposal['領域']}"):
                st.markdown(f"**課題**：{proposal['課題']}")
                st.markdown(f"**提言**：{proposal['提言']}")
        
        st.subheader("効果測定指標")
        st.markdown("""
        - 孤独感スコア
        - 孤立スコア
        - コミュニティ参加率
        - メンタルヘルス利用率
        - 相談相手の有無
        """)

# データソースページ
elif page == "データソース":
    st.header("データソース")
    st.markdown("""
    このプロジェクトでは、以下の公開データを使用しています。
    
    ### 1. 内閣府「人々のつながりに関する基礎調査」
    - **URL**: https://www.e-stat.go.jp/stat-search/files?toukei=00000004
    - **内容**: 孤独感、社会的交流、社会参加、各種支援に関する集計
    - **形式**: Excel（e-StatデータカタログAPIから取得）
    - **最新**: 令和7年（2025年）
    - **周期**: 年次
    
    ### 2. 内閣府「孤独・孤立の実態把握に関する全国調査」
    - **URL**: https://www.cao.go.jp/kodoku_koritsu/torikumi/zenkokuchousa.html
    - **内容**: 孤独・孤立の実態把握に関する全国調査
    - **形式**: PDF、CSV
    - **最新**: 令和7年（2025年）実施予定
    - **周期**: 年次
    
    ### 3. 厚生労働省「家庭の生活実態及び生活意識に関する調査」
    - **URL**: https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00450314&tstat=000001066889
    - **内容**: 会話相手、親族・友人への訪問、社会参加
    - **形式**: CSV
    - **最新**: 令和4年度
    - **周期**: 3年ごと
    """)

# フッター
st.markdown("---")
st.markdown("© 2026 青木 正人 | 孤独・孤立データ分析ポートフォリオ")
