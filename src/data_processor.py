import pandas as pd


def clean_data(df):
    """
    データのクリーニングを行う
    - 不要な列の削除
    - 欠損値処理
    - 列名の統一
    """
    # データのコピーを作成
    cleaned = df.copy()
    
    # 列名の前後の空白を削除
    cleaned.columns = cleaned.columns.str.strip()
    
    # 欠損値の確認
    cleaned = cleaned.dropna(how="all")
    
    return cleaned


def create_loneliness_score(df):
    """
    孤独感スコアを作成する
    UCL孤独感尺度3項目版を参考に、3項目の合計をスコアとする
    """
    # 実際の列名に応じて調整が必要
    loneliness_cols = [
        "自分には人とのつきあいがないと感じる",
        "自分は取り残されていると感じる",
        "自分は他の人たちから孤立していると感じる"
    ]
    
    available_cols = [col for col in loneliness_cols if col in df.columns]
    if available_cols:
        df["孤独感スコア"] = df[available_cols].sum(axis=1)
    
    return df


def create_isolation_score(df):
    """
    社会的孤立スコアを作成する
    相談相手の有無、社会参加の頻度などからスコアを作成
    """
    # 実際の列名に応じて調整が必要
    isolation_cols = [
        "相談相手の有無",
        "社会参加の機会の有無"
    ]
    
    available_cols = [col for col in isolation_cols if col in df.columns]
    if available_cols:
        df["孤立スコア"] = df[available_cols].sum(axis=1)
    
    return df
