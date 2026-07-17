import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_time_series(
    df: pd.DataFrame, x_col: str, y_col: str, title: str
) -> go.Figure:
    """
    時系列折れ線グラフを作成する
    """
    fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
    fig.update_layout(xaxis_title="年度", yaxis_title=y_col)
    return fig


def plot_bar_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color_col: str | None = None,
) -> go.Figure:
    """
    棒グラフを作成する
    """
    if color_col:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col, title=title, barmode="group")
    else:
        fig = px.bar(df, x=x_col, y=y_col, title=title)
    return fig


def plot_heatmap(
    df: pd.DataFrame, x_col: str, y_col: str, z_col: str, title: str
) -> go.Figure:
    """
    ヒートマップを作成する
    """
    pivot_df = df.pivot(index=y_col, columns=x_col, values=z_col)
    fig = px.imshow(pivot_df, title=title, color_continuous_scale="Reds")
    return fig
