import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data_loader import load_estat_loneliness
from src.data_processor import clean_data
from src.analyzer import calculate_summary_by_year, calculate_by_age
from src.proposal_generator import generate_proposal
from src.powerpoint_exporter import create_presentation
from scripts.upload_to_drive import upload_to_drive


def run_pipeline():
    """
    データ読み込み→分析→PowerPoint生成→Google Driveアップロードの一連の流れを実行
    """
    # データ読み込みと前処理
    df = load_estat_loneliness()
    df = clean_data(df)
    
    # 分析
    summary = calculate_summary_by_year(df)
    age_summary = calculate_by_age(df)
    proposals = generate_proposal(summary, age_summary)
    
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
