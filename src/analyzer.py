import pandas as pd

# 「総数」の性別ラベル（性別軸が入ったデータで全体系列を取り出すために使用）
_GENDER_TOTAL = "総数"


def _total_only(df: pd.DataFrame) -> pd.DataFrame:
    """
    性別列がある場合は「総数」行のみに絞り、後方互換の集計対象を得る。
    性別列が無い（旧スキーマ）場合はそのまま返す。
    """
    if "性別" in df.columns:
        return df[df["性別"] == _GENDER_TOTAL]
    return df


def calculate_summary_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """
    年度別の「全体」の孤独感割合をまとめる（性別＝総数を対象）

    戻り値: DataFrame（列: 調査年, 孤独感割合）
    """
    required = {"調査年", "年齢階級", "孤独感割合"}
    if not required.issubset(df.columns):
        return pd.DataFrame()

    overall = _total_only(df)
    overall = overall[overall["年齢階級"] == "全体"]
    if overall.empty:
        return pd.DataFrame()

    summary = (
        overall.groupby("調査年", as_index=False)["孤独感割合"]
        .mean()
        .sort_values("調査年")
        .reset_index(drop=True)
    )
    return summary


def calculate_by_age(df: pd.DataFrame) -> pd.DataFrame:
    """
    年度・年齢階級別の孤独感割合をまとめる（全体行は除く、性別＝総数を対象）

    戻り値: DataFrame（列: 調査年, 年齢階級, 孤独感割合）
    """
    required = {"調査年", "年齢階級", "孤独感割合"}
    if not required.issubset(df.columns):
        return pd.DataFrame()

    by_age = _total_only(df)
    by_age = by_age[by_age["年齢階級"] != "全体"]
    if by_age.empty:
        return pd.DataFrame()

    return by_age[["調査年", "年齢階級", "孤独感割合"]].reset_index(drop=True)


def calculate_by_attribute(df: pd.DataFrame, attribute: str) -> pd.DataFrame:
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


def calculate_age_gap(df: pd.DataFrame) -> pd.DataFrame:
    """
    年度ごとに、年齢階級間の孤独感割合の最大・最小と較差を算出する（性別＝総数）。

    戻り値: DataFrame（列: 調査年, 最高年齢階級, 最高割合, 最低年齢階級,
            最低割合, 較差）
    """
    by_age = calculate_by_age(df)
    if by_age.empty:
        return pd.DataFrame()

    records: list[dict[str, object]] = []
    for year, group in by_age.groupby("調査年"):
        hi = group.loc[group["孤独感割合"].idxmax()]
        lo = group.loc[group["孤独感割合"].idxmin()]
        records.append(
            {
                "調査年": year,
                "最高年齢階級": hi["年齢階級"],
                "最高割合": round(float(hi["孤独感割合"]), 1),
                "最低年齢階級": lo["年齢階級"],
                "最低割合": round(float(lo["孤独感割合"]), 1),
                "較差": round(float(hi["孤独感割合"] - lo["孤独感割合"]), 1),
            }
        )
    return pd.DataFrame(records).sort_values("調査年").reset_index(drop=True)


def calculate_gender_gap(df: pd.DataFrame, age_class: str = "全体") -> pd.DataFrame:
    """
    年度ごとに男女の孤独感割合の差（男性－女性）を算出する。

    引数:
        age_class: 対象の年齢階級（既定は "全体"）

    戻り値: DataFrame（列: 調査年, 男性, 女性, 男女差）
    """
    required = {"調査年", "性別", "年齢階級", "孤独感割合"}
    if not required.issubset(df.columns):
        return pd.DataFrame()

    target = df[df["年齢階級"] == age_class]
    pivot = target.pivot_table(
        index="調査年", columns="性別", values="孤独感割合", aggfunc="mean"
    )
    if "男性" not in pivot.columns or "女性" not in pivot.columns:
        return pd.DataFrame()

    result = pivot[["男性", "女性"]].copy()
    result["男女差"] = (result["男性"] - result["女性"]).round(1)
    return result.reset_index().sort_values("調査年").reset_index(drop=True)


def calculate_trend_change(df: pd.DataFrame) -> pd.DataFrame:
    """
    年度別（全体・総数）の孤独感割合について、前年差と前年比変化率を算出する。

    戻り値: DataFrame（列: 調査年, 孤独感割合, 前年差, 変化率）
            変化率は前年比の百分率（%）。初年度の前年差・変化率は欠損。
    """
    summary = calculate_summary_by_year(df)
    if summary.empty or len(summary) < 2:
        return pd.DataFrame()

    summary = summary.sort_values("調査年").reset_index(drop=True)
    summary["前年差"] = summary["孤独感割合"].diff().round(1)
    summary["変化率"] = (
        summary["孤独感割合"].pct_change() * 100
    ).round(1)
    return summary


def calculate_correlation(
    loneliness_df: pd.DataFrame, isolation_df: pd.DataFrame
) -> pd.DataFrame:
    """
    孤独感割合と各孤立指標の相関係数（ピアソン）を算出する。

    引数:
        loneliness_df: 列に 調査年/性別/年齢階級/孤独感割合 を含む
        isolation_df: 縦持ちの孤立指標（列: 調査年, 性別, 年齢階級, 指標, 割合）

    戻り値: DataFrame（列: 指標, 相関係数, サンプル数）。
            共通キーで結合できる観測が2件未満の指標は除外。
    """
    keys = ["調査年", "性別", "年齢階級"]
    lon_ok = set(keys + ["孤独感割合"]).issubset(loneliness_df.columns)
    iso_ok = set(keys + ["指標", "割合"]).issubset(isolation_df.columns)
    if not lon_ok or not iso_ok or loneliness_df.empty or isolation_df.empty:
        return pd.DataFrame()

    records: list[dict[str, object]] = []
    for indicator, group in isolation_df.groupby("指標"):
        merged = pd.merge(
            loneliness_df[keys + ["孤独感割合"]],
            group[keys + ["割合"]],
            on=keys,
            how="inner",
        ).dropna(subset=["孤独感割合", "割合"])
        if len(merged) < 2:
            continue
        corr = merged["孤独感割合"].corr(merged["割合"])
        if pd.isna(corr):
            continue
        records.append(
            {
                "指標": indicator,
                "相関係数": round(float(corr), 3),
                "サンプル数": int(len(merged)),
            }
        )
    return pd.DataFrame(records)
