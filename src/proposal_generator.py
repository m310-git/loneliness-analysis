from typing import Optional

import pandas as pd

# KPI目標の低減率（現状値に対する相対削減の目安）
_MID_TERM_RATIO = 0.95  # 3年：5%削減
_LONG_TERM_RATIO = 0.90  # 5年：10%削減


def _reduce(rate: float, ratio: float) -> float:
    """現状値に低減率を掛けた目標値（小数第1位）"""
    return round(rate * ratio, 1)


def _roadmap(
    short_term: str, mid_term: str, long_term: str
) -> dict[str, str]:
    """短期・中期・長期の実施ロードマップをまとめる"""
    return {"短期": short_term, "中期": mid_term, "長期": long_term}


def generate_proposal(
    summary_df: Optional[pd.DataFrame],
    age_summary: Optional[pd.DataFrame] = None,
    gender_gap_df: Optional[pd.DataFrame] = None,
    correlation_df: Optional[pd.DataFrame] = None,
) -> list[dict[str, object]]:
    """
    孤独・孤立の分析結果に基づき、数値根拠に紐づく政策提言を生成する。

    各提言は以下の構造を持つ:
        領域 / 課題 / 提言 / 優先度 / 根拠 / 対象層 / KPI / 目標値 / ロードマップ

    引数:
        summary_df: 年度別の全体孤独感割合（列: 調査年, 孤独感割合）
        age_summary: 年度・年齢階級別の孤独感割合（列: 調査年, 年齢階級, 孤独感割合）
        gender_gap_df: 男女差（列: 調査年, 男性, 女性, 男女差）
        correlation_df: 孤独感と孤立指標の相関（列: 指標, 相関係数, サンプル数）
    """
    proposals: list[dict[str, object]] = []

    # 1. 全体トレンドに基づく提言
    if (
        summary_df is not None
        and "孤独感割合" in summary_df.columns
        and len(summary_df) >= 2
    ):
        first_rate = float(summary_df["孤独感割合"].iloc[0])
        latest_rate = float(summary_df["孤独感割合"].iloc[-1])
        first_year = int(summary_df["調査年"].iloc[0])
        latest_year = int(summary_df["調査年"].iloc[-1])
        mid_target = _reduce(latest_rate, _MID_TERM_RATIO)
        long_target = _reduce(latest_rate, _LONG_TERM_RATIO)

        if latest_rate > first_rate:
            proposals.append(
                {
                    "領域": "孤独感の全体対策",
                    "課題": (
                        f"全体の孤独感割合が{first_year}年の{first_rate:.1f}%から"
                        f"{latest_year}年の{latest_rate:.1f}%へ"
                        f"{latest_rate - first_rate:+.1f}pt上昇"
                    ),
                    "提言": "地域コミュニティの活性化と相互支援の仕組みを強化し、上昇トレンドを反転させる",
                    "優先度": "高",
                    "根拠": (
                        f"{first_year}→{latest_year}年で"
                        f"{latest_rate - first_rate:+.1f}pt（{first_rate:.1f}%→{latest_rate:.1f}%）"
                    ),
                    "対象層": "全世代（特に上昇に寄与した層）",
                    "KPI": "全体の孤独感割合",
                    "目標値": f"5年で{long_target:.1f}%（現状比10%減）",
                    "ロードマップ": _roadmap(
                        f"1年：実態把握と重点施策の設計（{latest_rate:.1f}%の維持・悪化防止）",
                        f"3年：{mid_target:.1f}%（現状比5%減）",
                        f"5年：{long_target:.1f}%（現状比10%減）",
                    ),
                }
            )
        else:
            proposals.append(
                {
                    "領域": "孤独感の全体対策",
                    "課題": (
                        f"全体の孤独感割合は{first_year}年の{first_rate:.1f}%から"
                        f"{latest_year}年の{latest_rate:.1f}%へ推移。改善傾向だが依然高水準"
                    ),
                    "提言": "効果的な既存施策を継続・拡大しつつ、水準そのものの引き下げを目指す",
                    "優先度": "中",
                    "根拠": (
                        f"{first_year}→{latest_year}年で"
                        f"{latest_rate - first_rate:+.1f}pt（{first_rate:.1f}%→{latest_rate:.1f}%）"
                    ),
                    "対象層": "全世代",
                    "KPI": "全体の孤独感割合",
                    "目標値": f"5年で{long_target:.1f}%（現状比10%減）",
                    "ロードマップ": _roadmap(
                        f"1年：改善要因の分析と横展開（{latest_rate:.1f}%）",
                        f"3年：{mid_target:.1f}%（現状比5%減）",
                        f"5年：{long_target:.1f}%（現状比10%減）",
                    ),
                }
            )

    # 2. 高リスク年齢層に基づく提言
    if (
        age_summary is not None
        and len(age_summary) > 0
        and "年齢階級" in age_summary.columns
    ):
        latest_year = int(age_summary["調査年"].max())
        latest = age_summary[age_summary["調査年"] == latest_year]
        if not latest.empty:
            top = latest.loc[latest["孤独感割合"].idxmax()]
            top_rate = float(top["孤独感割合"])
            mean_rate = round(float(latest["孤独感割合"].mean()), 1)
            long_target = _reduce(top_rate, _LONG_TERM_RATIO)
            proposals.append(
                {
                    "領域": "高リスク年齢層への重点支援",
                    "課題": (
                        f"{latest_year}年時点で「{top['年齢階級']}」の孤独感割合が"
                        f"{top_rate:.1f}%と最も高い（年齢平均{mean_rate:.1f}%）"
                    ),
                    "提言": "リスクの高い年齢層に重点を置いた居場所づくり・オンライン相談を実施する",
                    "優先度": "高",
                    "根拠": (
                        f"{latest_year}年 年齢階級別最大値：{top['年齢階級']} {top_rate:.1f}%"
                        f"（年齢平均+{round(top_rate - mean_rate, 1):.1f}pt）"
                    ),
                    "対象層": f"{top['年齢階級']}",
                    "KPI": f"{top['年齢階級']}の孤独感割合",
                    "目標値": f"5年で{long_target:.1f}%（現状比10%減）",
                    "ロードマップ": _roadmap(
                        f"1年：{top['年齢階級']}向け相談チャネルの整備・利用促進",
                        f"3年：{_reduce(top_rate, _MID_TERM_RATIO):.1f}%（現状比5%減）",
                        f"5年：{long_target:.1f}%（現状比10%減、年齢平均並みへ）",
                    ),
                }
            )

    # 3. 男女差に基づく提言（最新年度で差が1.0pt以上の場合）
    if gender_gap_df is not None and not gender_gap_df.empty and "男女差" in gender_gap_df.columns:
        latest = gender_gap_df.sort_values("調査年").iloc[-1]
        gap = float(latest["男女差"])
        if abs(gap) >= 1.0:
            higher = "男性" if gap > 0 else "女性"
            higher_rate = float(latest["男性"] if gap > 0 else latest["女性"])
            year = int(latest["調査年"])
            proposals.append(
                {
                    "領域": "性差を踏まえた支援設計",
                    "課題": (
                        f"{year}年の全体で{higher}の孤独感割合が"
                        f"{higher_rate:.1f}%と、反対の性より{abs(gap):.1f}pt高い"
                    ),
                    "提言": f"{higher}が利用しやすい相談導線・アウトリーチを設計する",
                    "優先度": "中",
                    "根拠": f"{year}年 男女差 {gap:+.1f}pt（{higher}が高い）",
                    "対象層": f"{higher}",
                    "KPI": f"{higher}の孤独感割合と男女差",
                    "目標値": f"5年で男女差を{round(abs(gap) * 0.5, 1):.1f}pt以内に縮小",
                    "ロードマップ": _roadmap(
                        f"1年：{higher}の利用障壁の把握（相談実績の性別分析）",
                        f"3年：{higher}向けチャネルの本格運用、男女差{round(abs(gap) * 0.75, 1):.1f}pt以内",
                        f"5年：男女差{round(abs(gap) * 0.5, 1):.1f}pt以内",
                    ),
                }
            )

    # 4. 孤立指標との相関に基づく提言（最も相関の強い指標を優先）
    if correlation_df is not None and not correlation_df.empty and "相関係数" in correlation_df.columns:
        top_corr = correlation_df.loc[correlation_df["相関係数"].idxmax()]
        indicator = str(top_corr["指標"])
        corr_value = float(top_corr["相関係数"])
        if corr_value >= 0.3:
            proposals.append(
                {
                    "領域": "孤立要因への介入",
                    "課題": (
                        f"孤独感と「{indicator}」の相関が最も強い"
                        f"（相関係数 {corr_value:.2f}）"
                    ),
                    "提言": f"「{indicator}」を下げる施策（社会参加・交流機会の創出）に投資する",
                    "優先度": "高",
                    "根拠": (
                        f"孤独感割合と{indicator}のピアソン相関 {corr_value:.2f}"
                        f"（n={int(top_corr['サンプル数'])}）"
                    ),
                    "対象層": "孤立リスクの高い層（社会参加・交流が乏しい層）",
                    "KPI": indicator,
                    "目標値": "5年で当該指標を現状比10%減",
                    "ロードマップ": _roadmap(
                        "1年：地域資源のマッピングと参加プログラムの試行",
                        "3年：参加プログラムの横展開（当該指標を現状比5%減）",
                        "5年：当該指標を現状比10%減",
                    ),
                }
            )

    # 5. 予防的アプローチ（常設の基本提言）
    proposals.append(
        {
            "領域": "予防的アプローチ",
            "課題": "孤独・孤立の早期発見・早期介入の仕組みが不十分",
            "提言": "自治体・医療・福祉機関の連携によるケアマネジメント体制を構築する",
            "優先度": "高",
            "根拠": "早期介入は重症化・長期化の抑制に有効（分析全体を通じた示唆）",
            "対象層": "潜在的リスク層を含む全住民",
            "KPI": "相談窓口の認知率・利用率",
            "目標値": "5年で認知率50%以上・利用率の年次増加",
            "ロードマップ": _roadmap(
                "1年：多機関連携のプロトコル策定と窓口整備",
                "3年：デジタル相談を含む常時アクセス体制の確立",
                "5年：予防から介入までの一気通貫の運用定着",
            ),
        }
    )

    return proposals
