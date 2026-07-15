import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2 import service_account


def upload_to_drive(file_path, folder_id=None, credentials_path=None):
    """
    PowerPointファイルをGoogle Driveにアップロードする
    """
    if credentials_path is None:
        credentials_path = os.environ.get("GOOGLE_DRIVE_CREDENTIALS")
    
    if not credentials_path:
        raise ValueError("Google Driveのサービスアカウントキー（JSON）のパスを指定するか、環境変数 GOOGLE_DRIVE_CREDENTIALS を設定してください。")
    
    creds = service_account.Credentials.from_service_account_file(
        credentials_path,
        scopes=["https://www.googleapis.com/auth/drive"]
    )
    
    service = build("drive", "v3", credentials=creds)
    
    file_path = Path(file_path)
    file_metadata = {"name": file_path.name}
    if folder_id:
        file_metadata["parents"] = [folder_id]
    
    media = MediaFileUpload(str(file_path), resumable=True)
    file = service.files().create(body=file_metadata, media_body=media, fields="id").execute()
    
    print(f"アップロード完了。File ID: {file.get('id')}")
    return file.get("id")


if __name__ == "__main__":
    # 使用例
    output_file = project_root / "data" / "processed" / "loneliness_report.pptx"
    upload_to_drive(output_file)
