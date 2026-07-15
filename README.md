# 孤独・孤立データ分析ポートフォリオ

データ駆動型アプローチによる孤独・孤立対策の分析と政策提言

## 概要

このプロジェクトは、公開データを活用して孤独・孤立の現状を分析し、データに基づく政策提言を行うためのポートフォリオです。Streamlitを使用してインタラクティブなダッシュボードを構築し、分析結果を可視化します。

## 目的

- 孤独・孤立の現状をデータで可視化
- リスク因子を特定
- データに基づく政策提言
- 公共コンサルタントとしてのスキルを証明

## 技術スタック

- **言語**: Python
- **可視化**: Streamlit
- **データ分析**: pandas, plotly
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

## プロジェクト構成

```
loneliness-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── app.py
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   └── 設計書.md
├── notebooks/
├── scripts/
│   └── download_data.py
└── src/
    ├── __init__.py
    ├── data_loader.py
    ├── data_processor.py
    ├── analyzer.py
    ├── visualizer.py
    └── proposal_generator.py
```

## デプロイ

Streamlit Community Cloudにデプロイ予定

## ライセンス

MIT License
