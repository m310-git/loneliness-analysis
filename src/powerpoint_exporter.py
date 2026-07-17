from pathlib import Path
from typing import Union

import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt


def create_presentation(
    title: str,
    summary_df: pd.DataFrame,
    proposals: list[dict[str, object]],
    output_path: Union[str, Path],
) -> Path:
    """
    分析結果からPowerPointを作成する
    """
    prs = Presentation()

    # タイトルスライド
    slide_layout = prs.slide_layouts[0]  # Title Slide
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = "データ駆動型分析レポート"

    # 概要スライド
    slide_layout = prs.slide_layouts[1]  # Title and Content
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = "分析概要"
    content = slide.placeholders[1].text_frame
    content.text = "本レポートでは、孤独・孤立の実態把握に関する全国調査データを基に、時系列分析と属性別分析を行い、政策提言を導出しました。"

    # 年度別サマリースライド
    if not summary_df.empty:
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        slide.shapes.title.text = "年度別スコア推移"

        rows, cols = summary_df.shape[0] + 1, summary_df.shape[1]
        left = Inches(1)
        top = Inches(2)
        width = Inches(8)
        height = Inches(4)

        table = slide.shapes.add_table(rows, cols, left, top, width, height).table

        # 列ヘッダー
        for i, col in enumerate(summary_df.columns):
            table.cell(0, i).text = str(col)

        # データ行
        for i, row in summary_df.iterrows():
            for j, value in enumerate(row):
                table.cell(i + 1, j).text = str(value)

    # 提言スライド
    if proposals:
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        slide.shapes.title.text = "政策提言"
        text_frame = slide.placeholders[1].text_frame
        text_frame.text = ""

        for proposal in proposals:
            p = text_frame.add_paragraph()
            p.text = f"{proposal['優先度']}：{proposal['領域']}"
            p.font.bold = True
            p.font.size = Pt(18)
            p.level = 0

            for label, key in (
                ("課題", "課題"),
                ("提言", "提言"),
                ("根拠", "根拠"),
                ("対象層", "対象層"),
                ("KPI目標値", "目標値"),
            ):
                if key in proposal:
                    line = text_frame.add_paragraph()
                    line.text = f"{label}：{proposal[key]}"
                    line.font.size = Pt(12)
                    line.level = 1

    # 保存
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)
    print(f"PowerPointを {output_path} に保存しました。")

    return output_path
