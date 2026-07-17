import numpy as np
import pandas as pd

from src.data_processor import clean_data, split_overall_and_age


def test_clean_data_drops_non_numeric_and_casts():
    df = pd.DataFrame(
        {
            "調査年": ["2021", "2022", "2023"],
            "性別": ["総数", "総数", "総数"],
            "年齢階級": ["全体", "全体", "全体"],
            "孤独感割合": [19.0, "N/A", 20.0],
        }
    )
    cleaned = clean_data(df)

    # 数値化できない行は除外
    assert len(cleaned) == 2
    assert cleaned["孤独感割合"].tolist() == [19.0, 20.0]
    # 調査年は整数型
    assert str(cleaned["調査年"].dtype) == "Int64"


def test_clean_data_drops_all_nan_rows():
    df = pd.DataFrame(
        {
            "調査年": [2021, np.nan],
            "性別": ["総数", np.nan],
            "年齢階級": ["全体", np.nan],
            "孤独感割合": [19.0, np.nan],
        }
    )
    cleaned = clean_data(df)
    assert len(cleaned) == 1


def test_split_overall_and_age(loneliness_df):
    overall, by_age = split_overall_and_age(loneliness_df)
    assert (overall["年齢階級"] == "全体").all()
    assert (by_age["年齢階級"] != "全体").all()
