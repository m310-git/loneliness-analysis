import pandas as pd
import streamlit as st

from src.analyzer import (
    calculate_age_gap,
    calculate_by_age,
    calculate_correlation,
    calculate_gender_gap,
    calculate_summary_by_year,
    calculate_trend_change,
)

# 自作モジュールのインポート
from src.data_loader import load_estat_loneliness, load_isolation_indicators
from src.data_processor import clean_data
from src.proposal_generator import generate_proposal
from src.visualizer import plot_bar_chart, plot_time_series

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
    """e-Stat孤独感データを読み込み、前処理まで行う"""
    try:
        df = load_estat_loneliness()
        df = clean_data(df)
        return df
    except (FileNotFoundError, ValueError):
        return None


@st.cache_data
def load_isolation():
    """孤立指標（社会的交流・社会参加・支援利用）を読み込む"""
    try:
        iso = load_isolation_indicators()
        return iso if not iso.empty else None
    except (FileNotFoundError, ValueError):
        return None

df = load_data()
iso_df = load_isolation()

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

    # 主要インサイト（実データから算出）
    if df is not None:
        st.markdown("---")
        st.header("主要インサイト（実データより）")
        summary = calculate_summary_by_year(df)
        trend = calculate_trend_change(df)
        age_gap = calculate_age_gap(df)
        corr = calculate_correlation(df, iso_df) if iso_df is not None else None

        cols = st.columns(3)
        if not summary.empty:
            first, latest = summary.iloc[0], summary.iloc[-1]
            cols[0].metric(
                f"全体の孤独感割合（{int(latest['調査年'])}年）",
                f"{latest['孤独感割合']:.1f}%",
                f"{latest['孤独感割合'] - first['孤独感割合']:+.1f}pt vs {int(first['調査年'])}年",
                delta_color="inverse",
            )
        if age_gap is not None and not age_gap.empty:
            latest_gap = age_gap.iloc[-1]
            cols[1].metric(
                f"最も高い年齢層（{int(latest_gap['調査年'])}年）",
                f"{latest_gap['最高年齢階級']} {latest_gap['最高割合']:.1f}%",
                f"最低層と{latest_gap['較差']:.1f}pt差",
                delta_color="off",
            )
        if corr is not None and not corr.empty:
            top = corr.loc[corr["相関係数"].idxmax()]
            cols[2].metric(
                "孤独感と最も相関する孤立指標",
                f"{top['指標']}",
                f"相関係数 {top['相関係数']:.2f}",
                delta_color="off",
            )
        if not trend.empty:
            st.caption(
                "年度別トレンド："
                + " → ".join(
                    f"{int(r['調査年'])}年 {r['孤独感割合']:.1f}%"
                    for _, r in trend.iterrows()
                )
            )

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
        st.warning(
            "データファイルが見つかりません。"
            "`python -m scripts.download_data` を実行して e-Stat データを取得してください。"
        )
    else:
        st.subheader("読み込んだデータ")
        st.markdown(
            "内閣府「人々のつながりに関する基礎調査」の第1-2表から、"
            "孤独感（直接質問）で「しばしばある・常にある」＋「時々ある」と回答した人の"
            "割合（＝孤独感がある割合）を年度・年齢階級別に抽出しています。"
        )
        st.dataframe(df)

        st.subheader("データ前処理")
        st.markdown("""
        - e-Stat集計表（Excel）からの指標抽出
        - 年度によって異なる表レイアウトの正規化
        - 「上段：件数／下段：％」構造からの割合取得
        - データ型変換・欠損処理
        """)

        # 年度別サマリー
        summary = calculate_summary_by_year(df)
        if not summary.empty:
            st.subheader("年度別サマリー（全体の孤独感割合）")
            st.dataframe(summary)

        # トレンド変化率
        trend = calculate_trend_change(df)
        if not trend.empty:
            st.subheader("年度トレンドの変化率")
            st.caption("前年差（pt）と前年比変化率（%）")
            st.dataframe(trend)

        # 年齢階級間の較差
        age_gap = calculate_age_gap(df)
        if not age_gap.empty:
            st.subheader("年齢階級間の較差")
            st.caption("各年度で最も高い年齢層と最も低い年齢層の差")
            st.dataframe(age_gap)

        # 男女差
        gender_gap = calculate_gender_gap(df)
        if not gender_gap.empty:
            st.subheader("男女差（全体）")
            st.caption("男性－女性の孤独感割合の差（pt）")
            st.dataframe(gender_gap)

        # 孤立指標との相関
        if iso_df is not None:
            corr = calculate_correlation(df, iso_df)
            if not corr.empty:
                st.subheader("孤独感と孤立指標の相関")
                st.caption(
                    "年度・性別・年齢階級を共通キーに、孤独感割合と各孤立指標の"
                    "ピアソン相関係数を算出"
                )
                st.dataframe(corr)

# 可視化ページ
elif page == "可視化":
    st.header("データ可視化")
    st.markdown("分析結果の可視化を表示します")

    if df is None:
        st.warning(
            "データファイルが見つかりません。"
            "`python -m scripts.download_data` を実行して e-Stat データを取得してください。"
        )
    else:
        summary = calculate_summary_by_year(df)

        if not summary.empty:
            # 折れ線グラフ（全体の推移）
            st.subheader("孤独感がある人の割合の推移（全体）")
            fig = plot_time_series(
                summary, "調査年", "孤独感割合", "孤独感がある人の割合の推移（全体）"
            )
            st.plotly_chart(fig, use_container_width=True)

        # 年齢階級別分析
        age_summary = calculate_by_age(df)
        if not age_summary.empty:
            years = sorted(age_summary["調査年"].dropna().unique())
            selected_year = st.selectbox("表示する調査年を選択", years, index=len(years) - 1)
            year_df = age_summary[age_summary["調査年"] == selected_year]
            st.subheader(f"{selected_year}年 年齢階級別の孤独感割合")
            fig = plot_bar_chart(
                year_df, "年齢階級", "孤独感割合", f"{selected_year}年 年齢階級別の孤独感割合"
            )
            st.plotly_chart(fig, use_container_width=True)

            # 全年度の年齢階級別推移（グループ棒グラフ）
            st.subheader("年齢階級別の孤独感割合の推移")
            fig = plot_bar_chart(
                age_summary, "調査年", "孤独感割合", "年齢階級別の孤独感割合の推移", "年齢階級"
            )
            st.plotly_chart(fig, use_container_width=True)

        # 性別の推移（全体）
        gender_df = df[(df["年齢階級"] == "全体") & (df["性別"].isin(["男性", "女性"]))]
        if not gender_df.empty:
            st.subheader("性別ごとの孤独感割合の推移（全体）")
            fig = plot_bar_chart(
                gender_df, "調査年", "孤独感割合", "性別ごとの孤独感割合の推移（全体）", "性別"
            )
            st.plotly_chart(fig, use_container_width=True)

# 政策提言ページ
elif page == "政策提言":
    st.header("政策提言")
    st.markdown("データに基づく政策提言を表示します")

    if df is None:
        st.warning(
            "データファイルが見つかりません。"
            "`python -m scripts.download_data` を実行して e-Stat データを取得してください。"
        )
    else:
        summary = calculate_summary_by_year(df)
        age_summary = calculate_by_age(df)
        gender_gap = calculate_gender_gap(df)
        correlation = (
            calculate_correlation(df, iso_df) if iso_df is not None else None
        )

        proposals = generate_proposal(
            summary, age_summary, gender_gap, correlation
        )

        st.caption("各提言は実データの数値根拠・対象層・KPI目標値・実施ロードマップに紐づいています。")
        for proposal in proposals:
            with st.expander(f"{proposal['優先度']}：{proposal['領域']}"):
                st.markdown(f"**課題**：{proposal['課題']}")
                st.markdown(f"**提言**：{proposal['提言']}")
                st.markdown(f"**根拠となる数値**：{proposal['根拠']}")
                st.markdown(f"**対象層**：{proposal['対象層']}")
                st.markdown(f"**KPI**：{proposal['KPI']}")
                st.markdown(f"**KPI目標値**：{proposal['目標値']}")
                roadmap = proposal["ロードマップ"]
                st.markdown("**実施ロードマップ**")
                st.markdown(
                    f"- 短期：{roadmap['短期']}\n"
                    f"- 中期：{roadmap['中期']}\n"
                    f"- 長期：{roadmap['長期']}"
                )

        st.subheader("効果測定指標（KPI）")
        st.caption("KPIの現状値は実データから算出しています。")
        kpi_rows = []
        if not summary.empty:
            latest = summary.iloc[-1]
            kpi_rows.append(
                {
                    "指標": "全体の孤独感割合",
                    "現状値": f"{latest['孤独感割合']:.1f}%（{int(latest['調査年'])}年）",
                    "目標値": f"5年で{round(latest['孤独感割合'] * 0.9, 1):.1f}%（現状比10%減）",
                }
            )
        age_gap = calculate_age_gap(df)
        if not age_gap.empty:
            lg = age_gap.iloc[-1]
            kpi_rows.append(
                {
                    "指標": f"高リスク層（{lg['最高年齢階級']}）の孤独感割合",
                    "現状値": f"{lg['最高割合']:.1f}%（{int(lg['調査年'])}年）",
                    "目標値": f"5年で{round(lg['最高割合'] * 0.9, 1):.1f}%（現状比10%減）",
                }
            )
        if iso_df is not None and correlation is not None and not correlation.empty:
            top = correlation.loc[correlation["相関係数"].idxmax()]
            iso_latest = iso_df[
                (iso_df["指標"] == top["指標"])
                & (iso_df["性別"] == "総数")
                & (iso_df["年齢階級"] == "全体")
            ].sort_values("調査年")
            current = (
                f"{iso_latest.iloc[-1]['割合']:.1f}%（{int(iso_latest.iloc[-1]['調査年'])}年）"
                if not iso_latest.empty
                else "—"
            )
            kpi_rows.append(
                {
                    "指標": f"{top['指標']}（孤独感と相関{top['相関係数']:.2f}）",
                    "現状値": current,
                    "目標値": "5年で現状比10%減",
                }
            )
        if kpi_rows:
            st.dataframe(pd.DataFrame(kpi_rows), use_container_width=True)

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
