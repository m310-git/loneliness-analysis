import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

import pandas as pd

from src.estat_client import EstatClient

# プロジェクトルートのパスを取得
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
ESTAT_DIR = RAW_DIR / "estat"
PROCESSED_DIR = DATA_DIR / "processed"

# 抽出対象の年齢階級（8区分）
_AGE_PATTERN = re.compile(
    r"(16～19歳|20～29歳|30～39歳|40～49歳|"
    r"50～59歳|60～69歳|70～79歳|80歳以上)"
)

# 性別の区分ラベル
GENDER_TOTAL = "総数"
GENDER_MALE = "男性"
GENDER_FEMALE = "女性"


def _normalize_text(value: object) -> str:
    """
    全角数字を半角に、波ダッシュ類・カンマ類を統一し、空白を除去して比較しやすくする
    """
    text = str(value)
    for zenkaku, hankaku in zip("０１２３４５６７８９", "0123456789"):
        text = text.replace(zenkaku, hankaku)
    text = text.replace("〜", "～").replace("~", "～").replace("－", "-")
    text = text.replace("，", "、")
    return text.strip().replace("　", "").replace(" ", "")


def _to_number(value: object) -> Optional[float]:
    """
    セルの値を数値に変換する。変換できない場合は None を返す
    """
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return None


@dataclass(frozen=True)
class IndicatorSpec:
    """カテゴリごとの読み込み仕様（対象シート・抽出列・出力列名）"""

    slug: str
    value_column: str
    # 対象シートのタイトル（表番号を除いた説明部）が満たすべきキーワード群
    title_keywords: tuple[str, ...]
    # 合算対象の列を判定するマッチャー（複数指定した列を足し合わせる）
    column_matchers: tuple[Callable[[str], bool], ...]


LONELINESS_SPEC = IndicatorSpec(
    slug="loneliness",
    value_column="孤独感割合",
    title_keywords=("孤独感",),
    column_matchers=(
        lambda c: "しばしば" in c,
        lambda c: c.startswith("時々"),
    ),
)

ISOLATION_SPECS: dict[str, IndicatorSpec] = {
    "social-interaction": IndicatorSpec(
        slug="social_interaction",
        value_column="対面交流なし割合",
        title_keywords=("コミュニケーション頻度", "同居していない"),
        column_matchers=(lambda c: c == "全くない",),
    ),
    "social-participation": IndicatorSpec(
        slug="social_participation",
        value_column="社会参加なし割合",
        title_keywords=("社会活動への参加",),
        column_matchers=(lambda c: c.startswith("特に参加"),),
    ),
    "support": IndicatorSpec(
        slug="support",
        value_column="支援利用なし割合",
        title_keywords=("支援",),
        column_matchers=(lambda c: c == "受けていない",),
    ),
}


def _title_matches(title: str, keywords: tuple[str, ...]) -> bool:
    """
    シート先頭のタイトルが「性×年齢階級別（性別，年齢階級別）の<topic>」形式で
    かつ指定キーワードを含むかを判定する。
    （都市規模別や配偶者別などのクロス集計シートを除外する）
    """
    normalized = _normalize_text(title)
    descriptive = re.sub(r"^(表|第)?[0-9]+-[0-9]+(表)?[:：]?", "", normalized)
    prefixes = ("性×年齢階級別", "性別、年齢階級別")
    if not any(descriptive.startswith(prefix) for prefix in prefixes):
        return False
    # 「性×年齢階級別、配偶者の有無別」などクロス項目が続くシートを除外
    if descriptive.startswith("性×年齢階級別、"):
        return False
    return all(keyword in normalized for keyword in keywords)


def _find_topic_sheet(
    excel_file: pd.ExcelFile, keywords: tuple[str, ...]
) -> Optional[str]:
    """タイトルが条件を満たす最初のシート名を返す"""
    for sheet_name in excel_file.sheet_names:
        title = pd.read_excel(
            excel_file, sheet_name=sheet_name, header=None, nrows=1
        ).iloc[0, 0]
        if _title_matches(str(title), keywords):
            return sheet_name
    return None


def _locate_count_column(df: pd.DataFrame) -> Optional[int]:
    """
    回答者数（n）列の位置を返す。見つからない場合は最初に「100」が現れる
    列（％行の合計列）を用いる。ラベル列数はこの列インデックスに等しい。
    """
    for i in range(min(15, len(df))):
        for j in range(df.shape[1]):
            if "回答者数" in _normalize_text(df.iat[i, j]):
                return j
    for i in range(min(20, len(df))):
        for j in range(min(4, df.shape[1])):
            if _to_number(df.iat[i, j]) == 100:
                return j
    return None


def _first_percent_row(df: pd.DataFrame, count_col: int) -> Optional[int]:
    """全体の％行（合計列が100の最初の行）のインデックスを返す"""
    for i in range(len(df)):
        if _to_number(df.iat[i, count_col]) == 100:
            return i
    return None


def _resolve_target_columns(
    df: pd.DataFrame,
    matchers: tuple[Callable[[str], bool], ...],
    header_end: int,
) -> Optional[list[int]]:
    """
    ヘッダー領域（0〜header_end行）から各マッチャーに合致する最初の列を返す。
    いずれかが見つからない場合は None。
    """
    columns: list[int] = []
    for matcher in matchers:
        found: Optional[int] = None
        for i in range(header_end):
            for j in range(df.shape[1]):
                if matcher(_normalize_text(df.iat[i, j])):
                    found = j
                    break
            if found is not None:
                break
        if found is None:
            return None
        columns.append(found)
    return columns


def _classify_gender(raw_label: str, current: str) -> str:
    """
    ラベルから性別ブロックを判定する。男女どちらも含む見出し行では
    現在の性別を維持する（結合セルで空欄になる行にも対応するため繰り越す）。
    """
    has_male = "男" in raw_label
    has_female = "女" in raw_label
    if has_male and has_female:
        return current
    if has_male:
        return GENDER_MALE
    if has_female:
        return GENDER_FEMALE
    return current


def _parse_gender_age_sheet(
    df: pd.DataFrame, year: int, matchers: tuple[Callable[[str], bool], ...]
) -> list[tuple[int, str, str, float]]:
    """
    「性×年齢階級別」表から (調査年, 性別, 年齢階級, 割合) を抽出する。

    集計表は「上段：件数／下段：％」構造で、ラベル行の次行（％行）から割合を取得する。
    性別は総数→男性→女性のブロック順に並び、結合セルで空欄になる行は
    直前の性別を繰り越して判定する。年度によりレイアウト（ラベル列数・
    シート番号・年齢の全角表記）が異なるため動的に検出する。
    """
    count_col = _locate_count_column(df)
    if count_col is None:
        return []
    first_pct = _first_percent_row(df, count_col)
    if first_pct is None:
        return []

    target_cols = _resolve_target_columns(df, matchers, header_end=first_pct)
    if target_cols is None:
        return []

    label_col_count = max(count_col, 1)
    results: list[tuple[int, str, str, float]] = []
    current_gender = GENDER_TOTAL
    seen: set[tuple[str, str]] = set()

    for i in range(len(df) - 1):
        labels = [
            _normalize_text(df.iat[i, j])
            for j in range(label_col_count)
            if _normalize_text(df.iat[i, j]) not in ("", "nan")
        ]
        if not labels:
            continue
        raw = "".join(labels)

        current_gender = _classify_gender(raw, current_gender)
        if "再掲" in raw:
            continue

        # ％行（次行）から対象列の割合を合計する
        value = 0.0
        valid = True
        for col in target_cols:
            part = _to_number(df.iat[i + 1, col])
            if part is None:
                valid = False
                break
            value += part
        if not valid:
            continue

        age_match = _AGE_PATTERN.search(raw)
        if age_match:
            key = (current_gender, age_match.group(1))
            if key not in seen:
                results.append((year, current_gender, age_match.group(1), round(value, 1)))
                seen.add(key)
        elif "全体" in raw or "計" in raw or raw in {"総数", "男性", "女性", "男", "女"}:
            key = (current_gender, "全体")
            if key not in seen:
                results.append((year, current_gender, "全体", round(value, 1)))
                seen.add(key)

    return results


def _year_from_dir(path: Path) -> Optional[int]:
    """ファイルの親ディレクトリ名（西暦年）を数値で返す"""
    try:
        return int(path.parent.name)
    except ValueError:
        return None


def _load_category(spec: IndicatorSpec) -> pd.DataFrame:
    """
    data/raw/estat/{年}/r*_{slug}.xls(x) を読み込み、
    「性×年齢階級別」表から指標割合を年度・性別・年齢階級別に抽出する。
    """
    excel_files = sorted(ESTAT_DIR.glob(f"*/r*_{spec.slug}.xls*"))
    if not excel_files:
        raise FileNotFoundError(
            f"{ESTAT_DIR} に {spec.slug} データ(xls/xlsx)が見つかりません。"
            "`python -m scripts.download_data` でダウンロードしてください。"
        )

    rows: list[tuple[int, str, str, float]] = []
    for file in excel_files:
        year = _year_from_dir(file)
        if year is None:
            continue
        excel_file = pd.ExcelFile(file)
        sheet_name = _find_topic_sheet(excel_file, spec.title_keywords)
        if sheet_name is None:
            continue
        df = pd.read_excel(file, sheet_name=sheet_name, header=None)
        rows.extend(_parse_gender_age_sheet(df, year, spec.column_matchers))

    result = pd.DataFrame(
        rows, columns=["調査年", "性別", "年齢階級", spec.value_column]
    )
    return result.sort_values(["調査年", "性別", "年齢階級"]).reset_index(drop=True)


def load_estat_loneliness() -> pd.DataFrame:
    """
    孤独感（直接質問）で「孤独感がある」割合を年度・性別・年齢階級別に抽出する。
    「孤独感がある」＝「しばしばある・常にある」＋「時々ある」の％。

    戻り値: DataFrame（列: 調査年, 性別, 年齢階級, 孤独感割合）
    """
    result = _load_category(LONELINESS_SPEC)
    if result.empty:
        raise ValueError("孤独感データを抽出できませんでした。集計表の形式を確認してください。")
    return result


def load_estat_isolation(category: str) -> pd.DataFrame:
    """
    社会的孤立を示す指標（対面交流・社会参加・支援利用の「なし」割合）を
    年度・性別・年齢階級別に抽出する。

    引数:
        category: "social-interaction" / "social-participation" / "support"

    戻り値: DataFrame（列: 調査年, 性別, 年齢階級, <指標割合>）
    """
    if category not in ISOLATION_SPECS:
        raise ValueError(
            f"未対応のカテゴリです: {category}. "
            f"利用可能: {', '.join(ISOLATION_SPECS)}"
        )
    return _load_category(ISOLATION_SPECS[category])


def load_isolation_indicators() -> pd.DataFrame:
    """
    3カテゴリの孤立指標を縦持ち（long）形式でまとめて返す。

    戻り値: DataFrame（列: 調査年, 性別, 年齢階級, 指標, 割合）
    """
    frames: list[pd.DataFrame] = []
    for category, spec in ISOLATION_SPECS.items():
        try:
            df = load_estat_isolation(category)
        except FileNotFoundError:
            continue
        if df.empty:
            continue
        df = df.rename(columns={spec.value_column: "割合"})
        df["指標"] = spec.value_column
        frames.append(df[["調査年", "性別", "年齢階級", "指標", "割合"]])
    if not frames:
        return pd.DataFrame(columns=["調査年", "性別", "年齢階級", "指標", "割合"])
    return pd.concat(frames, ignore_index=True)


def load_estat_api(stats_data_id: str, app_id: Optional[str] = None) -> dict:
    """
    e-Stat APIを使用してデータを取得する。
    app_idが未指定の場合は環境変数 ESTAT_APP_ID を参照する。
    """
    return EstatClient(app_id=app_id).get_stats_data(stats_data_id)
