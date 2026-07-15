import plotly.express as px
import plotly.graph_objects as go


def plot_time_series(df, x_col, y_col, title):
    """
    時系列折れ線グラフを作成する
    """
    fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
    fig.update_layout(xaxis_title="年度", yaxis_title=y_col)
    return fig


def plot_bar_chart(df, x_col, y_col, title, color_col=None):
    """
    棒グラフを作成する
    """
    if color_col:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col, title=title, barmode="group")
    else:
        fig = px.bar(df, x=x_col, y=y_col, title=title)
    return fig


def plot_heatmap(df, x_col, y_col, z_col, title):
    """
    ヒートマップを作成する
    """
    pivot_df = df.pivot(index=y_col, columns=x_col, values=z_col)
    fig = px.imshow(pivot_df, title=title, color_continuous_scale="Reds")
    return fig
