import os
import sys
from pathlib import Path

# プロジェクトルートをPythonパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data_loader import load_estat_api


def download_from_estat(stats_data_id, output_path, app_id=None):
    """
    e-Stat APIからデータを取得し、JSONファイルとして保存する
    """
    data = load_estat_api(stats_data_id, app_id)
    
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    import json
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"データを {output_path} に保存しました。")


if __name__ == "__main__":
    # 使用例
    # 人々のつながりに関する基礎調査の統計表ID（実際のIDに置き換える）
    stats_data_id = "000001227583"
    output_path = project_root / "data" / "raw" / "r6_kodoku.json"
    
    download_from_estat(stats_data_id, output_path)
