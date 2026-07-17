import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def loneliness_sheet() -> pd.DataFrame:
    """
    「性×年齢階級別の孤独感」表を模した生データ（ヘッダーなし）。
    「上段：件数／下段：％」構造で、総数→男性→女性のブロックを持つ。
    孤独感がある割合＝「しばしばある・常にある」＋「時々ある」。
    """
    nan = np.nan
    rows = [
        ["表1-2 性×年齢階級別の孤独感", nan, nan, nan, nan, nan],
        [nan, nan, nan, nan, nan, "(上段：件数／下段：％）"],
        [nan, nan, "孤独感（直接質問）", nan, nan, nan],
        [nan, "回答者数（n）", "しばしばある・常にある", "時々ある", "たまにある", "決してない"],
        # 総数・全体
        ["全体", 1000, 50, 150, 300, 500],
        [nan, 100, 5.0, 15.0, 30.0, 50.0],
        # 総数・16～19歳
        ["16～19歳", 200, 12, 36, 60, 92],
        [nan, 100, 6.0, 18.0, 30.0, 46.0],
        # 総数・20～29歳
        ["20～29歳", 300, 30, 60, 90, 120],
        [nan, 100, 10.0, 20.0, 30.0, 40.0],
        # （再掲）は除外されること
        ["（再掲）20～64歳", 500, 40, 60, 150, 250],
        [nan, 100, 8.0, 12.0, 30.0, 50.0],
        # 男性・全体
        ["男性", 480, 24, 72, 144, 240],
        [nan, 100, 5.0, 15.0, 30.0, 50.0],
        # 男性・16～19歳（結合セルで性別ラベルが空欄でも繰り越す想定）
        ["16～19歳", 100, 4, 12, 30, 54],
        [nan, 100, 4.0, 12.0, 30.0, 54.0],
        # 女性・全体
        ["女性", 520, 26, 104, 156, 234],
        [nan, 100, 5.0, 20.0, 30.0, 45.0],
        # 女性・16～19歳
        ["16～19歳", 100, 3, 12, 30, 55],
        [nan, 100, 3.0, 12.0, 30.0, 55.0],
    ]
    return pd.DataFrame(rows)


@pytest.fixture
def loneliness_df() -> pd.DataFrame:
    """整形済みの孤独感割合データ（複数年・性別・年齢階級）"""
    records = []
    year_rate = {2021: 18.0, 2022: 20.0, 2023: 19.0}
    for year, base in year_rate.items():
        records.append((year, "総数", "全体", base))
        records.append((year, "総数", "20～29歳", base + 5))
        records.append((year, "総数", "70～79歳", base - 5))
        records.append((year, "男性", "全体", base + 1))
        records.append((year, "女性", "全体", base - 1))
    return pd.DataFrame(
        records, columns=["調査年", "性別", "年齢階級", "孤独感割合"]
    )


@pytest.fixture
def isolation_df() -> pd.DataFrame:
    """孤立指標（縦持ち）のサンプル"""
    records = []
    age_level = {"全体": 50.0, "20～29歳": 60.0, "70～79歳": 40.0}
    for year in (2021, 2022, 2023):
        for gender in ("総数", "男性", "女性"):
            for age in ("全体", "20～29歳", "70～79歳"):
                value = age_level[age] + (year - 2021) * 2
                records.append((year, gender, age, "社会参加なし割合", value))
    return pd.DataFrame(
        records, columns=["調査年", "性別", "年齢階級", "指標", "割合"]
    )
