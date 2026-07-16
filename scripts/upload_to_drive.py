import json
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GoogleAuthRequest
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = ["https://www.googleapis.com/auth/drive"]


def _load_oauth_credentials(credentials_path, token_path):
    """
    OAuth 2.0 デスクトップアプリフローで認証情報を取得する。
    初回はブラウザで承認し、token_path に保存して再利用する。
    """
    credentials_path = Path(credentials_path)
    token_path = Path(token_path)
    creds = None

    if token_path.exists():
        from google.oauth2.credentials import Credentials as UserCredentials
        creds = UserCredentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("トークンの有効期限切れ。更新中...", flush=True)
            creds.refresh(GoogleAuthRequest())
        else:
            print("初回認証を開始します。ブラウザが開きます。", flush=True)
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
            creds = flow.run_local_server(port=0)
            print("認証完了。", flush=True)

        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")
        print(f"OAuth トークンを {token_path} に保存しました。", flush=True)

    return creds


def _load_service_account_credentials(credentials_path):
    """
    サービスアカウントの認証情報を取得する。
    """
    return service_account.Credentials.from_service_account_file(
        credentials_path, scopes=SCOPES
    )


def _detect_credential_type(credentials_info):
    """
    認証情報 JSON の種別を判定する。
    """
    if credentials_info.get("type") == "service_account":
        return "service_account"
    if "installed" in credentials_info or "web" in credentials_info:
        return "oauth"
    return "unknown"


def upload_to_drive(file_path, folder_id=None, credentials_path=None, token_path=None):
    """
    PowerPointファイルをGoogle Driveにアップロードする。
    credentials_path がサービスアカウントキーか OAuth client_secret かを自動判定する。
    """
    if credentials_path is None:
        credentials_path = os.environ.get("GOOGLE_DRIVE_CREDENTIALS")

    if not credentials_path:
        raise ValueError(
            "Google Driveの認証情報（JSON）のパスを指定するか、"
            "環境変数 GOOGLE_DRIVE_CREDENTIALS を設定してください。"
        )

    credentials_path = Path(credentials_path)
    if not credentials_path.exists():
        raise FileNotFoundError(f"認証情報ファイルが見つかりません: {credentials_path}")

    try:
        credentials_info = json.loads(credentials_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"認証情報ファイルのJSON解析に失敗しました: {e}")

    credential_type = _detect_credential_type(credentials_info)

    if credential_type == "service_account":
        creds = _load_service_account_credentials(credentials_path)
    elif credential_type == "oauth":
        if token_path is None:
            token_path = os.environ.get("GOOGLE_DRIVE_TOKEN", project_root / "token.json")
        creds = _load_oauth_credentials(credentials_path, token_path)
    else:
        raise ValueError(
            "未対応の認証情報形式です。サービスアカウントキー（type=service_account）"
            "または OAuth 2.0 デスクトップアプリの client_secret.json を指定してください。"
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
    output_file = project_root / "data" / "processed" / "loneliness_report.pptx"
    upload_to_drive(output_file)
