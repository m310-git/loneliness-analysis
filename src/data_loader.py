import os
import pandas as pd
from pathlib import Path

# プロジェクトルートのパスを取得
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"


def load_csv_files():
    """
    data/raw/ディレクトリ内のCSVファイルを読み込む
    ファイル名に年度を含むCSVを連結して1つのDataFrameにする
    """
    csv_files = sorted(RAW_DIR.glob("*.csv"))
    
    if not csv_files:
        raise FileNotFoundError(f"{RAW_DIR} にCSVファイルが見つかりません。e-StatからCSVをダウンロードしてください。")
    
    dataframes = []
    for file in csv_files:
        df = pd.read_csv(file, encoding="utf-8")
        # ファイル名から年度を抽出（例: r6_kodoku.csv -> 2024）
        year = extract_year_from_filename(file.stem)
        if year:
            df["調査年"] = year
        dataframes.append(df)
    
    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df


def extract_year_from_filename(filename):
    """
    ファイル名から令和年度を西暦に変換する
    例: r6, r06, reiwa6, 令和6年 -> 2024
    """
    import re
    
    # 令和X年またはrXの形式を探す
    match = re.search(r'(reiwa|令和|r|R)\s*([0-9]{1,2})', filename)
    if match:
        reiwa_year = int(match.group(2))
        # 令和元年 = 2019
        return 2018 + reiwa_year
    
    # 西暦4桁の形式も探す
    match = re.search(r'(20[0-9]{2})', filename)
    if match:
        return int(match.group(1))
    
    return None


def load_estat_api(stats_data_id, app_id=None):
    """
    e-Stat APIを使用してデータを取得する
    app_idが未指定の場合は環境変数 ESTAT_APP_ID を参照する
    """
    import requests
    
    if app_id is None:
        app_id = os.environ.get("ESTAT_APP_ID")
    
    if not app_id:
        raise ValueError("e-Stat APIのapp_idが必要です。環境変数 ESTAT_APP_ID を設定するか、引数で指定してください。")
    
    base_url = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData"
    params = {
        "appId": app_id,
        "statsDataId": stats_data_id,
        "metaGetFlg": "Y",
        "sectionHeaderFlg": "1"
    }
    
    response = requests.get(base_url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()
