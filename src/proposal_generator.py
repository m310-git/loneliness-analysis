def generate_proposal(summary_df, age_summary=None):
    """
    孤独感割合の分析結果に基づく政策提言を生成する

    引数:
        summary_df: 年度別の全体孤独感割合（列: 調査年, 孤独感割合）
        age_summary: 年度・年齢階級別の孤独感割合（列: 調査年, 年齢階級, 孤独感割合）
    """
    proposals = []

    # 時系列トレンドの分析
    if summary_df is not None and "孤独感割合" in summary_df.columns and len(summary_df) >= 2:
        first_rate = summary_df["孤独感割合"].iloc[0]
        latest_rate = summary_df["孤独感割合"].iloc[-1]
        first_year = summary_df["調査年"].iloc[0]
        latest_year = summary_df["調査年"].iloc[-1]

        if latest_rate > first_rate:
            proposals.append({
                "領域": "孤独感の対策",
                "課題": (
                    f"孤独感がある人の割合が{first_year}年の{first_rate:.1f}%から"
                    f"{latest_year}年の{latest_rate:.1f}%へ上昇"
                ),
                "提言": "地域コミュニティの活性化と相互支援の仕組みを強化する",
                "優先度": "高",
            })
        else:
            proposals.append({
                "領域": "孤独感の対策",
                "課題": (
                    f"孤独感がある人の割合は{first_year}年の{first_rate:.1f}%から"
                    f"{latest_year}年の{latest_rate:.1f}%へ推移。改善傾向だが依然として高水準"
                ),
                "提言": "効果的な取り組みを継続・拡大しつつ、高リスク層への支援を強化する",
                "優先度": "中",
            })

    # 年齢階級別の分析（最新年度でリスクの高い年齢層を特定）
    if age_summary is not None and len(age_summary) > 0 and "年齢階級" in age_summary.columns:
        latest_year = age_summary["調査年"].max()
        latest = age_summary[age_summary["調査年"] == latest_year]
        if not latest.empty:
            top = latest.loc[latest["孤独感割合"].idxmax()]
            proposals.append({
                "領域": "年齢層別アプローチ",
                "課題": (
                    f"{latest_year}年時点で「{top['年齢階級']}」の孤独感割合が"
                    f"{top['孤独感割合']:.1f}%と最も高い"
                ),
                "提言": "リスクの高い年齢層に重点を置いた居場所づくり・相談支援を実施する",
                "優先度": "高",
            })

    # 基本提言
    proposals.append({
        "領域": "予防的アプローチ",
        "課題": "孤独・孤立の早期発見・早期介入の仕組みが不十分",
        "提言": "自治体・医療・福祉機関の連携によるケアマネジメント体制を構築する",
        "優先度": "高",
    })

    return proposals
