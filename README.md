# 孤独・孤立データ分析ポートフォリオ

データ駆動型アプローチによる孤独・孤立対策の分析と政策提言

## 概要

このプロジェクトは、公開データ（内閣府「人々のつながりに関する基礎調査」、e-StatデータカタログAPIのExcel）を活用して孤独・孤立の現状を分析し、データに基づく政策提言を行うためのポートフォリオです。Streamlitを使用してインタラクティブなダッシュボードを構築し、分析結果を可視化します。

## 主要インサイト（2021〜2025年・実データより）

- **全体の孤独感割合は2025年で18.2%**。2021年の19.0%から-0.8pt、2022年の20.7%をピークに緩やかに低下（19.0→20.7→19.6→19.7→18.2%）。
- **若年層ほど高い**：2025年は30〜39歳が22.1%で最も高く、最も低い70〜79歳（13.1%）と9.0ptの較差。
- **孤立指標との相関**：孤独感割合は「社会参加なし割合」と最も強く相関（r=0.70）。次いで「対面交流なし割合」（r=0.58）、「支援利用なし割合」（r=0.52）。
- **性差**：2025年（全体）は男性19.0%・女性17.3%で、男性が+1.7pt高い。

> 孤独感がある割合＝孤独感（直接質問）で「しばしばある・常にある」＋「時々ある」と回答した人の割合。

![ダッシュボード](docs/images/dashboard.png)

## 目的

- 孤独・孤立の現状をデータで可視化
- リスク因子を特定
- データに基づく政策提言
- 公共コンサルタントとしてのスキルを証明

## 技術スタック

- **言語**: Python
- **可視化**: Streamlit, plotly
- **データ分析**: pandas
- **データ取得**: e-StatデータカタログAPI（Excel）, requests
- **レポート**: python-pptx（PowerPoint）
- **テスト/Lint/CI**: pytest, ruff, GitHub Actions
- **バージョン管理**: Git

## 機能

- データ収集・前処理
- データ分析・可視化
- 政策提言の生成
- インタラクティブなダッシュボード

## インストール

```bash
pip install -r requirements.txt
```

## 実行

```bash
streamlit run app.py
```

## データ取得方法

### e-Stat APIを使用（推奨）
「人々のつながりに関する基礎調査」は統計データAPIではなく、データカタログAPIで
Excelファイルとして公開されています。

1. https://www.e-stat.go.jp/api/api-info/api-guide でアプリケーションIDを取得
2. `.env.example` を `.env` にコピーし、`ESTAT_APP_ID` を設定
3. ダウンロード対象を確認

```bash
python -m scripts.download_data --list-only
```

4. 全年度・全カテゴリを取得

```bash
python -m scripts.download_data
```

取得ファイルは `data/raw/estat/{調査年}/`、出典情報とSHA-256は
`data/raw/estat/manifest.json` に保存されます。年度・カテゴリを限定する場合：

```bash
python -m scripts.download_data \
  --years 2021 2022 2023 2024 2025 \
  --categories loneliness social-interaction
```

カテゴリは `loneliness`、`social-interaction`、`social-participation`、`support`
を指定できます。

### e-Statから手動ダウンロード
https://www.e-stat.go.jp/stat-search/files?toukei=00000004 からExcelファイルを
ダウンロードし、`data/raw/` に配置することもできます。

## レポート生成（PowerPoint）

分析結果からPowerPointレポートを生成します。Google Driveへのアップロードは任意で、
`--no-upload` を付けるとローカル生成（`data/processed/loneliness_report.pptx`）のみで完結します。

```bash
# ローカルのPPTX生成のみ（Google認証不要）
python -m scripts.run_analysis --no-upload

# 生成後にGoogle Driveへアップロード（要 GOOGLE_DRIVE_FOLDER_ID と認証情報）
python -m scripts.run_analysis
```

## テスト・Lint

```bash
pip install -r requirements-dev.txt
pytest          # 単体テスト（Excelパース／前処理／集計／提言ロジック）
ruff check .    # Lint
```

CI（GitHub Actions, `.github/workflows/ci.yml`）で push / PR ごとに ruff と pytest を実行します。

## プロジェクト構成

```
loneliness-analysis/
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .gitignore
├── app.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   ├── 設計書.md
│   └── images/
│       └── dashboard.png
├── scripts/
│   ├── download_data.py
│   ├── run_analysis.py
│   └── upload_to_drive.py
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_processor.py
│   ├── analyzer.py
│   ├── visualizer.py
│   ├── proposal_generator.py
│   ├── estat_client.py
│   └── powerpoint_exporter.py
└── tests/
    ├── conftest.py
    ├── test_data_loader.py
    ├── test_data_processor.py
    ├── test_analyzer.py
    └── test_proposal_generator.py
```

## デプロイ

Streamlit Community Cloudにデプロイ予定

## ライセンス

MIT License
