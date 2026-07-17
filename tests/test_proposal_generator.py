import pandas as pd

from src.proposal_generator import generate_proposal

_STRUCTURED_KEYS = {"領域", "課題", "提言", "優先度", "根拠", "対象層", "KPI", "目標値", "ロードマップ"}


def _summary(first: float, latest: float) -> pd.DataFrame:
    return pd.DataFrame({"調査年": [2021, 2025], "孤独感割合": [first, latest]})


def test_rising_trend_branch():
    proposals = generate_proposal(_summary(18.0, 20.0))
    trend = proposals[0]
    assert trend["優先度"] == "高"
    assert "上昇" in trend["課題"]
    # 構造化フィールドがすべて揃っている
    assert _STRUCTURED_KEYS.issubset(trend.keys())
    assert set(trend["ロードマップ"].keys()) == {"短期", "中期", "長期"}


def test_improving_trend_branch():
    proposals = generate_proposal(_summary(20.0, 18.0))
    trend = proposals[0]
    assert trend["優先度"] == "中"
    assert "改善傾向" in trend["課題"]


def test_age_risk_branch():
    age = pd.DataFrame(
        {
            "調査年": [2025, 2025],
            "年齢階級": ["20～29歳", "70～79歳"],
            "孤独感割合": [25.0, 12.0],
        }
    )
    proposals = generate_proposal(_summary(18.0, 20.0), age)
    age_props = [p for p in proposals if p["領域"] == "高リスク年齢層への重点支援"]
    assert len(age_props) == 1
    assert age_props[0]["対象層"] == "20～29歳"
    assert "25.0%" in age_props[0]["課題"]


def test_gender_and_correlation_branches():
    gender_gap = pd.DataFrame(
        {"調査年": [2025], "男性": [21.0], "女性": [18.0], "男女差": [3.0]}
    )
    correlation = pd.DataFrame(
        {"指標": ["社会参加なし割合"], "相関係数": [0.7], "サンプル数": [100]}
    )
    proposals = generate_proposal(
        _summary(18.0, 20.0), None, gender_gap, correlation
    )
    areas = {p["領域"] for p in proposals}
    assert "性差を踏まえた支援設計" in areas
    assert "孤立要因への介入" in areas


def test_empty_input_still_returns_baseline():
    proposals = generate_proposal(None)
    # 予防的アプローチの基本提言は常に含まれる
    assert len(proposals) == 1
    assert proposals[0]["領域"] == "予防的アプローチ"
    assert _STRUCTURED_KEYS.issubset(proposals[0].keys())
