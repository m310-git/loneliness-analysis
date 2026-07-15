import hashlib
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


API_BASE_URL = "https://api.e-stat.go.jp/rest/3.0/app/json"
CONNECTIONS_STAT_CODE = "00000004"
CATEGORY_LABELS = {
    "loneliness": "孤独感に関する集計",
    "social-interaction": "孤立（社会的交流）に関する集計",
    "social-participation": "孤立（社会参加）に関する集計",
    "support": "孤立（各種支援）に関する集計",
}
CATEGORY_SLUGS = {
    label: alias.replace("-", "_")
    for alias, label in CATEGORY_LABELS.items()
}


class EstatAPIError(RuntimeError):
    pass


@dataclass(frozen=True)
class EstatResource:
    dataset_id: str
    resource_id: str
    year: int
    category: str
    title: str
    url: str
    data_format: str
    release_date: str

    def manifest_entry(self, local_path, sha256):
        entry = asdict(self)
        entry["local_path"] = str(local_path)
        entry["sha256"] = sha256
        return entry


class EstatClient:
    def __init__(self, app_id=None, timeout=60):
        self.app_id = app_id or os.environ.get("ESTAT_APP_ID")
        if not self.app_id:
            raise ValueError(
                "e-Stat APIのapp_idが必要です。環境変数 ESTAT_APP_ID を設定してください。"
            )

        self.timeout = timeout
        self.session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def get_stats_data(self, stats_data_id):
        root = self._api_request(
            "getStatsData",
            "GET_STATS_DATA",
            {
                "statsDataId": stats_data_id,
                "metaGetFlg": "Y",
                "sectionHeaderFlg": "1",
            },
        )
        return {"GET_STATS_DATA": root}

    def list_connections_resources(
        self,
        years=None,
        categories=None,
        limit=100,
    ):
        selected_years = set(years) if years else None
        selected_categories = set(categories) if categories else None
        resources = []
        start_position = 1

        while True:
            root = self._api_request(
                "getDataCatalog",
                "GET_DATA_CATALOG",
                {
                    "statsCode": CONNECTIONS_STAT_CODE,
                    "dataType": "XLS",
                    "limit": limit,
                    "startPosition": start_position,
                },
            )
            catalog = root.get("DATA_CATALOG_LIST_INF", {})
            if not isinstance(catalog, dict):
                break

            entries = self._as_list(catalog.get("DATA_CATALOG_INF"))
            for entry in entries:
                resources.extend(self._parse_catalog_entry(entry))

            result_info = catalog.get("RESULT_INF", {})
            if (
                not isinstance(result_info, dict)
                or "NEXT_KEY" not in result_info
            ):
                break
            start_position = int(result_info["NEXT_KEY"])

        if selected_years is not None:
            resources = [
                resource
                for resource in resources
                if resource.year in selected_years
            ]
        if selected_categories is not None:
            resources = [
                resource
                for resource in resources
                if resource.category in selected_categories
            ]

        category_order = {
            label: index
            for index, label in enumerate(CATEGORY_LABELS.values())
        }
        return sorted(
            resources,
            key=lambda resource: (
                resource.year,
                category_order.get(resource.category, len(category_order)),
                resource.title,
            ),
        )

    def download_resource(self, resource, output_dir, overwrite=False):
        parsed_url = urlparse(resource.url)
        if parsed_url.scheme != "https" or parsed_url.hostname not in {
            "e-stat.go.jp",
            "www.e-stat.go.jp",
        }:
            raise EstatAPIError(f"許可されていないダウンロードURLです: {resource.url}")

        response = self.session.get(
            resource.url,
            timeout=self.timeout,
            stream=True,
        )
        response.raise_for_status()

        suffix = self._download_suffix(
            response.headers.get("Content-Disposition", ""),
            resource.data_format,
        )
        reiwa_year = resource.year - 2018
        category_slug = CATEGORY_SLUGS.get(
            resource.category,
            resource.resource_id,
        )
        year_dir = Path(output_dir) / str(resource.year)
        year_dir.mkdir(parents=True, exist_ok=True)
        target = year_dir / f"r{reiwa_year}_{category_slug}{suffix}"

        if target.exists() and not overwrite:
            response.close()
            return target, self._sha256(target), False

        partial = year_dir / f".{target.name}.part"
        digest = hashlib.sha256()
        with partial.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 64):
                if chunk:
                    file.write(chunk)
                    digest.update(chunk)
        response.close()
        partial.replace(target)
        return target, digest.hexdigest(), True

    def _api_request(self, endpoint, root_key, params):
        request_params = {"appId": self.app_id, "lang": "J", **params}
        response = self.session.get(
            f"{API_BASE_URL}/{endpoint}",
            params=request_params,
            timeout=self.timeout,
        )
        response.raise_for_status()

        try:
            payload = response.json()
        except ValueError as error:
            raise EstatAPIError("e-Stat APIから不正なJSONが返されました。") from error

        root = payload.get(root_key)
        if not isinstance(root, dict):
            raise EstatAPIError("e-Stat APIのレスポンス形式が不正です。")

        result = root.get("RESULT", {})
        if not isinstance(result, dict):
            raise EstatAPIError("e-Stat APIの結果情報がありません。")

        status = int(result.get("STATUS", -1))
        if status not in {0, 1}:
            message = result.get("ERROR_MSG", "不明なエラー")
            raise EstatAPIError(f"e-Stat APIエラー（status={status}）: {message}")
        return root

    def _parse_catalog_entry(self, entry):
        if not isinstance(entry, dict):
            return []

        dataset = entry.get("DATASET", {})
        if not isinstance(dataset, dict):
            return []
        dataset_title = dataset.get("TITLE", {})
        if not isinstance(dataset_title, dict):
            return []

        year = dataset_title.get("SURVEY_DATE")
        category = dataset_title.get("TABULATION_SUB_CATEGORY1")
        resource_group = entry.get("RESOURCES", {})
        if (
            not isinstance(year, int)
            or not isinstance(category, str)
            or not isinstance(resource_group, dict)
        ):
            return []

        parsed_resources = []
        for resource in self._as_list(resource_group.get("RESOURCE")):
            if not isinstance(resource, dict):
                continue
            resource_title = resource.get("TITLE", {})
            if not isinstance(resource_title, dict):
                resource_title = {}
            url = resource.get("URL")
            if not isinstance(url, str):
                continue
            parsed_resources.append(
                EstatResource(
                    dataset_id=str(entry.get("@id", "")),
                    resource_id=str(resource.get("@id", "")),
                    year=year,
                    category=category,
                    title=str(resource_title.get("NAME", "")),
                    url=url,
                    data_format=str(resource.get("FORMAT", "")),
                    release_date=str(resource.get("RELEASE_DATE", "")),
                )
            )
        return parsed_resources

    @staticmethod
    def _as_list(value):
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            return [value]
        return []

    @staticmethod
    def _download_suffix(content_disposition, data_format):
        match = re.search(
            r"filename\*=UTF-8''([^;]+)",
            content_disposition,
            re.I,
        )
        if match:
            suffix = Path(unquote(match.group(1))).suffix.lower()
            if suffix in {".xls", ".xlsx", ".csv", ".pdf"}:
                return suffix
        return {
            "XLS": ".xlsx",
            "CSV": ".csv",
            "PDF": ".pdf",
        }.get(data_format.upper(), ".dat")

    @staticmethod
    def _sha256(path):
        digest = hashlib.sha256()
        with Path(path).open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 64), b""):
                digest.update(chunk)
        return digest.hexdigest()
