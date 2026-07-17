import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    e-Statから抽出した孤独感割合データのクリーニングを行う
    - 列名の前後の空白を除去
    - 全行が欠損の行を除去
    - 孤独感割合を数値型に変換
    """
    cleaned = df.copy()

    # 列名の前後の空白を削除
    cleaned.columns = cleaned.columns.str.strip()

    # 全行が欠損の行を除去
    cleaned = cleaned.dropna(how="all")

    # 孤独感割合を数値型に変換（変換できない値は欠損に）
    if "孤独感割合" in cleaned.columns:
        cleaned["孤独感割合"] = pd.to_numeric(
            cleaned["孤独感割合"], errors="coerce"
        )
        cleaned = cleaned.dropna(subset=["孤独感割合"])

    # 調査年を整数型に変換
    if "調査年" in cleaned.columns:
        cleaned["調査年"] = pd.to_numeric(
            cleaned["調査年"], errors="coerce"
        ).astype("Int64")

    return cleaned.reset_index(drop=True)


def split_overall_and_age(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    全体行（年齢階級=全体）と年齢階級別行を分割して返す

    戻り値: (全体DataFrame, 年齢階級別DataFrame)
    """
    if "年齢階級" not in df.columns:
        return df, pd.DataFrame(columns=df.columns)

    overall = df[df["年齢階級"] == "全体"].reset_index(drop=True)
    by_age = df[df["年齢階級"] != "全体"].reset_index(drop=True)
    return overall, by_age
