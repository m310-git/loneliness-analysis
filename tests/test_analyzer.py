import pandas as pd

from src.analyzer import (
    calculate_age_gap,
    calculate_by_age,
    calculate_correlation,
    calculate_gender_gap,
    calculate_summary_by_year,
    calculate_trend_change,
)


def test_summary_by_year_uses_total_only(loneliness_df):
    summary = calculate_summary_by_year(loneliness_df)
    # 総数の全体のみを対象にする（男性・女性は混入しない）
    assert summary[summary["調査年"] == 2021]["孤独感割合"].iloc[0] == 18.0
    assert summary[summary["調査年"] == 2022]["孤独感割合"].iloc[0] == 20.0


def test_by_age_excludes_overall_and_other_genders(loneliness_df):
    by_age = calculate_by_age(loneliness_df)
    assert (by_age["年齢階級"] != "全体").all()
    # 総数のみ（5レコード×年ではなく、年齢2区分×3年）
    assert len(by_age) == 6


def test_age_gap(loneliness_df):
    gap = calculate_age_gap(loneliness_df)
    row = gap[gap["調査年"] == 2021].iloc[0]
    # 20～29歳(23.0) が最高、70～79歳(13.0) が最低 → 較差10.0
    assert row["最高年齢階級"] == "20～29歳"
    assert row["最低年齢階級"] == "70～79歳"
    assert row["較差"] == 10.0


def test_gender_gap(loneliness_df):
    gap = calculate_gender_gap(loneliness_df)
    row = gap[gap["調査年"] == 2021].iloc[0]
    # 男性19.0 - 女性17.0 = 2.0
    assert row["男女差"] == 2.0


def test_trend_change(loneliness_df):
    trend = calculate_trend_change(loneliness_df)
    row2022 = trend[trend["調査年"] == 2022].iloc[0]
    # 18.0 -> 20.0：前年差 +2.0
    assert row2022["前年差"] == 2.0
    assert round(row2022["変化率"], 1) == round(2.0 / 18.0 * 100, 1)


def test_correlation(loneliness_df, isolation_df):
    corr = calculate_correlation(loneliness_df, isolation_df)
    assert "社会参加なし割合" in corr["指標"].tolist()
    row = corr[corr["指標"] == "社会参加なし割合"].iloc[0]
    assert row["サンプル数"] >= 2


def test_functions_handle_missing_columns():
    empty = pd.DataFrame({"調査年": [2021]})
    assert calculate_summary_by_year(empty).empty
    assert calculate_by_age(empty).empty
    assert calculate_age_gap(empty).empty
    assert calculate_gender_gap(empty).empty
    assert calculate_trend_change(empty).empty
    assert calculate_correlation(empty, empty).empty
