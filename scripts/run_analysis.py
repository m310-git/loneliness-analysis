import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.analyzer import (
    calculate_by_age,
    calculate_correlation,
    calculate_gender_gap,
    calculate_summary_by_year,
)
from src.data_loader import load_estat_loneliness, load_isolation_indicators
from src.data_processor import clean_data
from src.powerpoint_exporter import create_presentation
from src.proposal_generator import generate_proposal


def run_pipeline(upload: bool = True) -> Path:
    """
    データ読み込み→分析→PowerPoint生成（→任意でGoogle Driveアップロード）を実行する。

    引数:
        upload: True の場合のみ Google Drive へアップロードする。
                False（--no-upload）ならローカルのPPTX生成のみで完結する。

    戻り値: 生成したPPTXのパス
    """
    # データ読み込みと前処理
    df = load_estat_loneliness()
    df = clean_data(df)

    try:
        isolation = load_isolation_indicators()
    except FileNotFoundError:
        isolation = None

    # 分析
    summary = calculate_summary_by_year(df)
    age_summary = calculate_by_age(df)
    gender_gap = calculate_gender_gap(df)
    correlation = (
        calculate_correlation(df, isolation)
        if isolation is not None and not isolation.empty
        else None
    )
    proposals = generate_proposal(summary, age_summary, gender_gap, correlation)

    # PowerPoint生成
    output_path = project_root / "data" / "processed" / "loneliness_report.pptx"
    create_presentation(
        title="孤独・孤立データ分析レポート",
        summary_df=summary,
        proposals=proposals,
        output_path=output_path,
    )

    # Google Driveアップロード（任意）
    if upload:
        from scripts.upload_to_drive import upload_to_drive

        folder_id = os.environ.get("GOOGLE_DRIVE_FOLDER_ID")
        upload_to_drive(output_path, folder_id=folder_id)
    else:
        print("--no-upload が指定されたため、Google Driveへのアップロードはスキップしました。")

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="孤独・孤立データの分析パイプライン（PPTX生成、任意でDriveアップロード）"
    )
    parser.add_argument(
        "--no-upload",
        action="store_true",
        help="Google Driveへのアップロードを行わず、ローカルのPPTX生成のみで完結する",
    )
    args = parser.parse_args()
    run_pipeline(upload=not args.no_upload)


if __name__ == "__main__":
    main()
