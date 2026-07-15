import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data_loader import load_csv_files
from src.data_processor import clean_data, create_loneliness_score, create_isolation_score
from src.analyzer import calculate_summary_by_year, calculate_by_attribute
from src.proposal_generator import generate_proposal
from src.powerpoint_exporter import create_presentation
from scripts.upload_to_drive import upload_to_drive


def run_pipeline():
    """
    データ読み込み→分析→PowerPoint生成→Google Driveアップロードの一連の流れを実行
    """
    # データ読み込みと前処理
    df = load_csv_files()
    df = clean_data(df)
    df = create_loneliness_score(df)
    df = create_isolation_score(df)
    
    # 分析
    summary = calculate_summary_by_year(df)
    age_cols = [col for col in df.columns if "年齢" in col]
    attr_summary = calculate_by_attribute(df, age_cols[0]) if age_cols else None
    proposals = generate_proposal(summary, attr_summary)
    
    # PowerPoint生成
    output_path = project_root / "data" / "processed" / "loneliness_report.pptx"
    create_presentation(
        title="孤独・孤立データ分析レポート",
        summary_df=summary,
        proposals=proposals,
        output_path=output_path
    )
    
    # Google Driveアップロード
    folder_id = os.environ.get("GOOGLE_DRIVE_FOLDER_ID")
    upload_to_drive(output_path, folder_id=folder_id)


if __name__ == "__main__":
    run_pipeline()
