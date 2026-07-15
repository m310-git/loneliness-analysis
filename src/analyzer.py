import pandas as pd


def calculate_summary_by_year(df):
    """
    年度別の孤独感・孤立スコアの平均を計算する
    """
    if "調査年" not in df.columns:
        return pd.DataFrame()
    
    summary = df.groupby("調査年").agg({
        "孤独感スコア": "mean",
        "孤立スコア": "mean"
    }).reset_index()
    
    return summary


def calculate_by_attribute(df, attribute):
    """
    指定した属性で孤独感・孤立スコアを集計する
    """
    if attribute not in df.columns or "調査年" not in df.columns:
        return pd.DataFrame()
    
    summary = df.groupby(["調査年", attribute]).agg({
        "孤独感スコア": "mean",
        "孤立スコア": "mean"
    }).reset_index()
    
    return summary
