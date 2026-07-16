import pandas as pd


def calculate_summary_by_year(df):
    """
    年度別の「全体」の孤独感割合をまとめる

    戻り値: DataFrame（列: 調査年, 孤独感割合）
    """
    required = {"調査年", "年齢階級", "孤独感割合"}
    if not required.issubset(df.columns):
        return pd.DataFrame()

    overall = df[df["年齢階級"] == "全体"]
    if overall.empty:
        return pd.DataFrame()

    summary = (
        overall.groupby("調査年", as_index=False)["孤独感割合"]
        .mean()
        .sort_values("調査年")
        .reset_index(drop=True)
    )
    return summary


def calculate_by_age(df):
    """
    年度・年齢階級別の孤独感割合をまとめる（全体行は除く）

    戻り値: DataFrame（列: 調査年, 年齢階級, 孤独感割合）
    """
    required = {"調査年", "年齢階級", "孤独感割合"}
    if not required.issubset(df.columns):
        return pd.DataFrame()

    by_age = df[df["年齢階級"] != "全体"]
    if by_age.empty:
        return pd.DataFrame()

    return by_age[["調査年", "年齢階級", "孤独感割合"]].reset_index(drop=True)


def calculate_by_attribute(df, attribute):
    """
    指定した属性（例: 年齢階級）で孤独感割合を集計する
    後方互換のために残している

    戻り値: DataFrame（列: 調査年, 属性, 孤独感割合）
    """
    if attribute not in df.columns or "調査年" not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby(["調査年", attribute], as_index=False)["孤独感割合"]
        .mean()
        .reset_index(drop=True)
    )
