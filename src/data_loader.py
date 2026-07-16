import re
import pandas as pd
from pathlib import Path

from src.estat_client import EstatClient

# プロジェクトルートのパスを取得
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
ESTAT_DIR = RAW_DIR / "estat"
PROCESSED_DIR = DATA_DIR / "processed"

# 抽出対象の年齢階級（8区分）
_AGE_PATTERN = re.compile(
    r"^(16～19歳|20～29歳|30～39歳|40～49歳|"
    r"50～59歳|60～69歳|70～79歳|80歳以上)$"
)


def _normalize_text(value):
    """
    全角数字を半角に、波ダッシュ類を統一し、空白を除去して比較しやすくする
    """
    text = str(value)
    for zenkaku, hankaku in zip("０１２３４５６７８９", "0123456789"):
        text = text.replace(zenkaku, hankaku)
    text = text.replace("〜", "～").replace("~", "～")
    return text.strip().replace("　", "").replace(" ", "")


def _to_number(value):
    """
    セルの値を数値に変換する。変換できない場合は None を返す
    """
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return None


def _find_loneliness_sheet(excel_file):
    """
    「第1-2表（性・年齢階級別の孤独感）」に相当するシート名を探す
    年度によってシート名が「第1-2表」「1-2」などと異なるため正規化して判定する
    """
    for sheet_name in excel_file.sheet_names:
        normalized = _normalize_text(sheet_name).replace("第", "").replace("表", "")
        if normalized == "1-2":
            return sheet_name
    return None


def _parse_loneliness_sheet(df, year):
    """
    第1-2表のDataFrameから、孤独感（直接質問）で「孤独感がある」割合を抽出する
    「孤独感がある」= 「しばしばある・常にある」＋「時々ある」の％

    集計表は「上段：件数／下段：％」の2行構成のため、
    ラベル行の次行（％行）から割合を取得する。
    年度ごとにヘッダー位置・ラベル列数が異なるため動的に検出する。

    戻り値: [(調査年, 性別, 年齢階級, 孤独感割合), ...]
    """
    # 「しばしば」を含むヘッダー行を特定する
    header_row = None
    for i in range(len(df)):
        if any("しばしば" in str(cell) for cell in df.iloc[i]):
            header_row = i
            break
    if header_row is None:
        return []

    header_cells = [str(cell) for cell in df.iloc[header_row]]
    col_shibashiba = next(
        (j for j, c in enumerate(header_cells) if "しばしば" in c), None
    )
    col_tokidoki = next(
        (j for j, c in enumerate(header_cells) if _normalize_text(c).startswith("時々")),
        None,
    )
    # UCLA尺度の「10～12点」列の1つ左が回答者数（合計）列
    col_ucla_first = next(
        (
            j
            for j, c in enumerate(header_cells)
            if "10" in _normalize_text(c) and "12点" in _normalize_text(c)
        ),
        None,
    )
    if col_shibashiba is None or col_tokidoki is None or col_ucla_first is None:
        return []
    # 合計列より左がラベル列（年度により1〜2列）
    label_col_count = col_ucla_first - 1

    results = []
    seen_total = False
    seen_ages = set()

    for i in range(header_row + 1, len(df) - 1):
        # ラベル列の非空セルを集める（結合セルで空欄になることに対応）
        labels = [
            str(df.iat[i, j])
            for j in range(label_col_count)
            if str(df.iat[i, j]) != "nan"
        ]
        if not labels:
            continue

        # ％行（次行）から割合を取得
        pct_shibashiba = _to_number(df.iat[i + 1, col_shibashiba])
        pct_tokidoki = _to_number(df.iat[i + 1, col_tokidoki])
        if pct_shibashiba is None or pct_tokidoki is None:
            continue

        label = _normalize_text(labels[-1])
        joined = "".join(labels)
        gender = "男性" if "男" in joined else ("女性" if "女" in joined else "総数")
        rate = round(pct_shibashiba + pct_tokidoki, 1)

        if label == "全体" and not seen_total:
            # 全体（全回答者）の割合
            results.append((year, "総数", "全体", rate))
            seen_total = True
        elif _AGE_PATTERN.match(label) and gender == "総数" and label not in seen_ages:
            # 年齢階級別（総数）の割合。最初に出現するブロック（総数）を採用する
            results.append((year, "総数", label, rate))
            seen_ages.add(label)

    return results


def _year_from_dir(path):
    """
    ファイルの親ディレクトリ名（西暦年）を数値で返す
    """
    try:
        return int(path.parent.name)
    except ValueError:
        return None


def load_estat_loneliness():
    """
    data/raw/estat/{年}/r*_loneliness.xlsx を読み込み、
    孤独感（直接質問）で「孤独感がある」割合を年度・年齢階級別に抽出する

    戻り値: DataFrame（列: 調査年, 性別, 年齢階級, 孤独感割合）
    """
    excel_files = sorted(ESTAT_DIR.glob("*/r*_loneliness.xlsx"))
    if not excel_files:
        raise FileNotFoundError(
            f"{ESTAT_DIR} に孤独感データ(xlsx)が見つかりません。"
            "`python -m scripts.download_data` でダウンロードしてください。"
        )

    rows = []
    for file in excel_files:
        year = _year_from_dir(file)
        if year is None:
            continue
        excel_file = pd.ExcelFile(file)
        sheet_name = _find_loneliness_sheet(excel_file)
        if sheet_name is None:
            continue
        df = pd.read_excel(file, sheet_name=sheet_name, header=None)
        rows.extend(_parse_loneliness_sheet(df, year))

    if not rows:
        raise ValueError("孤独感データを抽出できませんでした。集計表の形式を確認してください。")

    result = pd.DataFrame(rows, columns=["調査年", "性別", "年齢階級", "孤独感割合"])
    return result.sort_values(["調査年", "年齢階級"]).reset_index(drop=True)


def load_estat_api(stats_data_id, app_id=None):
    """
    e-Stat APIを使用してデータを取得する
    app_idが未指定の場合は環境変数 ESTAT_APP_ID を参照する
    """
    return EstatClient(app_id=app_id).get_stats_data(stats_data_id)
