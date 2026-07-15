def generate_proposal(summary_df, attribute_summary=None):
    """
    分析結果に基づく政策提言を生成する
    """
    proposals = []
    
    # 時系列トレンドの分析
    if "孤独感スコア" in summary_df.columns and len(summary_df) >= 2:
        latest_score = summary_df["孤独感スコア"].iloc[-1]
        first_score = summary_df["孤独感スコア"].iloc[0]
        
        if latest_score > first_score:
            trend = "上昇傾向"
            proposals.append({
                "領域": "孤独感の対策",
                "課題": f"孤独感スコアが{first_score:.2f}から{latest_score:.2f}へ上昇",
                "提言": "地域コミュニティの活性化と相互支援の仕組みを強化する",
                "優先度": "高"
            })
        else:
            trend = "改善傾向"
            proposals.append({
                "領域": "孤独感の対策",
                "課題": "孤独感の改善が見られるが、引き続き注視が必要",
                "提言": "効果的な取り組みを継続・拡大する",
                "優先度": "中"
            })
    
    # 孤立スコアの分析
    if "孤立スコア" in summary_df.columns and len(summary_df) >= 2:
        latest_isolation = summary_df["孤立スコア"].iloc[-1]
        first_isolation = summary_df["孤立スコア"].iloc[0]
        
        if latest_isolation > first_isolation:
            proposals.append({
                "領域": "社会的孤立の対策",
                "課題": f"社会的孤立スコアが{first_isolation:.2f}から{latest_isolation:.2f}へ上昇",
                "提言": "デジタルと対面の両面から支援・交流の機会を創出する",
                "優先度": "高"
            })
    
    # 属性別の分析
    if attribute_summary is not None and len(attribute_summary) > 0:
        proposals.append({
            "領域": "属性別アプローチ",
            "課題": "年齢、性別、所得などによって孤独感・孤立感に差がある",
            "提言": "リスクの高い属性に対して重点的な支援を実施する",
            "優先度": "高"
        })
    
    # 基本提言
    proposals.append({
        "領域": "予防的アプローチ",
        "課題": "孤独・孤立の早期発見・早期介入の仕組みが不十分",
        "提言": "自治体・医療・福祉機関の連携によるケアマネジメント体制を構築する",
        "優先度": "高"
    })
    
    return proposals
