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

### 方法1：e-StatからCSVを手動ダウンロード（推奨）
1. https://www.e-stat.go.jp/stat-search/files?toukei=00000004 にアクセス
2. 「人々のつながりに関する基礎調査」の令和3年〜令和6年のCSVをダウンロード
3. `data/raw/` ディレクトリに配置
4. ファイル名に年度を含める（例: `r6_kodoku.csv`）

### 方法2：e-Stat APIを使用
1. https://www.e-stat.go.jp/api/ でアプリIDを取得
2. `.env.example` を `.env` にコピーし、`ESTAT_APP_ID` を設定
3. `python scripts/download_data.py` を実行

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
