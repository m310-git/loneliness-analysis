import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from src.estat_client import CATEGORY_LABELS, EstatAPIError, EstatClient


PROJECT_ROOT = Path(__file__).parent.parent


def build_parser():
    parser = argparse.ArgumentParser(
        description="e-Stat APIから「人々のつながりに関する基礎調査」を取得します。"
    )
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        help="取得する調査年（例: --years 2021 2022 2023 2024）",
    )
    parser.add_argument(
        "--categories",
        choices=tuple(CATEGORY_LABELS),
        nargs="+",
        help="取得する集計カテゴリ。省略時は全カテゴリを取得します。",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "estat",
        help="保存先ディレクトリ",
    )
    parser.add_argument(
        "--list-only",
        action="store_true",
        help="対象ファイルの一覧だけを表示します。",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="既存ファイルを上書きします。",
    )
    return parser


def main():
    load_dotenv(PROJECT_ROOT / ".env")
    args = build_parser().parse_args()
    categories = (
        [CATEGORY_LABELS[category] for category in args.categories]
        if args.categories
        else None
    )

    try:
        client = EstatClient()
        resources = client.list_connections_resources(
            years=args.years,
            categories=categories,
        )
        if not resources:
            print("指定条件に一致するe-Statデータがありません。", file=sys.stderr)
            return 1

        for resource in resources:
            print(
                f"{resource.year} | {resource.category} | "
                f"{resource.title} | {resource.resource_id}"
            )

        if args.list_only:
            return 0

        manifest_resources = []
        for resource in resources:
            path, sha256, downloaded = client.download_resource(
                resource,
                args.output_dir,
                overwrite=args.overwrite,
            )
            status = "保存" if downloaded else "既存"
            print(f"{status}: {path}")
            local_path = path.relative_to(args.output_dir)
            manifest_resources.append(
                resource.manifest_entry(local_path, sha256)
            )

        manifest = {
            "statistics_code": "00000004",
            "statistics_name": "人々のつながりに関する基礎調査",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "resources": manifest_resources,
        }
        manifest_path = args.output_dir / "manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        with manifest_path.open("w", encoding="utf-8") as file:
            json.dump(manifest, file, ensure_ascii=False, indent=2)
        print(f"マニフェスト: {manifest_path}")
        return 0
    except (EstatAPIError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
