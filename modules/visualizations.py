"""
modules/visualizations.py
Matplotlib and Seaborn chart builders with light-themed styling,
compatibility checking, and high-resolution export capabilities.
"""

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for server/web safety
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns


# Apply consistent clean light styling
def _apply_light_theme():
    sns.set_theme(style="whitegrid", font="sans-serif")
    plt.rcParams.update({
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#CCCCCC",
        "axes.grid": True,
        "grid.color": "#ECEFF1",
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
        "text.color": "#212529",
        "axes.labelcolor": "#212529",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
    })


def plot_bar_chart(
    df: pd.DataFrame,
    cat_col: str,
    val_col: Optional[str] = None,
    agg_func: str = "sum",
    title: str = "Bar Chart",
    orientation: str = "vertical",
    top_n: int = 10,
    palette: str = "Blues_r",
    figsize: Tuple[int, int] = (10, 5),
) -> plt.Figure:
    """
    Renders a vertical or horizontal bar chart with data labels and formatted axes.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    # Prepare data
    if val_col and val_col in df.columns:
        if agg_func == "mean":
            agg_data = df.groupby(cat_col)[val_col].mean()
        elif agg_func == "count":
            agg_data = df.groupby(cat_col)[val_col].count()
        else:
            agg_data = df.groupby(cat_col)[val_col].sum()
    else:
        agg_data = df[cat_col].value_counts()

    agg_data = agg_data.sort_values(ascending=False)
    if top_n and top_n > 0:
        agg_data = agg_data.head(top_n)

    categories = agg_data.index.astype(str).tolist()
    values = agg_data.values

    colors = sns.color_palette(palette, len(categories))

    if orientation == "horizontal":
        # Invert so largest is at the top
        categories = categories[::-1]
        values = values[::-1]
        colors = colors[::-1]
        bars = ax.barh(categories, values, color=colors, edgecolor="#B0BEC5", height=0.65)
        ax.set_xlabel(f"{agg_func.capitalize()} of {val_col}" if val_col else "Count")
        ax.set_ylabel(cat_col)
        ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f}"))
        # Add labels
        max_val = max(values) if len(values) > 0 and max(values) > 0 else 1
        for bar in bars:
            w = bar.get_width()
            ax.text(w + (max_val * 0.01), bar.get_y() + bar.get_height()/2, f"{w:,.0f}",
                    va="center", ha="left", fontsize=9, color="#37474F", fontweight="semibold")
        ax.set_xlim(0, max_val * 1.15)
    else:
        bars = ax.bar(categories, values, color=colors, edgecolor="#B0BEC5", width=0.6)
        ax.set_xlabel(cat_col)
        ax.set_ylabel(f"{agg_func.capitalize()} of {val_col}" if val_col else "Count")
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
        plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")
        # Add labels
        max_val = max(values) if len(values) > 0 and max(values) > 0 else 1
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + (max_val * 0.015), f"{h:,.0f}",
                    ha="center", va="bottom", fontsize=8.5, color="#37474F", fontweight="semibold")
        ax.set_ylim(0, max_val * 1.15)

    ax.set_title(title, pad=15)
    fig.tight_layout()
    return fig


def plot_line_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    agg_func: str = "sum",
    title: str = "Trend Line Chart",
    show_markers: bool = True,
    line_color: str = "#1E88E5",
    figsize: Tuple[int, int] = (10, 5),
) -> plt.Figure:
    """
    Renders a clean time series or progression line chart.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    # Aggregate if multiple entries per x
    if agg_func == "mean":
        agg_data = df.groupby(x_col)[y_col].mean()
    elif agg_func == "count":
        agg_data = df.groupby(x_col)[y_col].count()
    else:
        agg_data = df.groupby(x_col)[y_col].sum()

    x_vals = [str(x) for x in agg_data.index]
    y_vals = agg_data.values

    marker_style = "o" if show_markers else None
    ax.plot(x_vals, y_vals, marker=marker_style, markersize=6, color=line_color,
            linewidth=2.5, label=f"{agg_func.capitalize()} of {y_col}")

    # Shaded fill under curve
    ax.fill_between(range(len(x_vals)), y_vals, alpha=0.12, color=line_color)

    ax.set_title(title, pad=15)
    ax.set_xlabel(x_col)
    ax.set_ylabel(f"{agg_func.capitalize()} of {y_col}")
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")

    # Annotate min and max points
    if len(y_vals) > 2:
        max_idx = int(np.argmax(y_vals))
        min_idx = int(np.argmin(y_vals))
        ax.annotate(f"Peak: {y_vals[max_idx]:,.0f}", (x_vals[max_idx], y_vals[max_idx]),
                    textcoords="offset points", xytext=(0, 10), ha="center",
                    fontweight="bold", color="#1565C0",
                    arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1))

    ax.legend(loc="upper left", frameon=True, facecolor="#FFFFFF")
    fig.tight_layout()
    return fig


def plot_pie_chart(
    df: pd.DataFrame,
    cat_col: str,
    val_col: Optional[str] = None,
    agg_func: str = "sum",
    title: str = "Composition Pie Chart",
    top_n: int = 6,
    figsize: Tuple[int, int] = (8, 6),
) -> plt.Figure:
    """
    Renders an elegant donut or pie chart grouping remaining categories into 'Other'.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    if val_col and val_col in df.columns:
        agg_data = df.groupby(cat_col)[val_col].agg(agg_func).sort_values(ascending=False)
    else:
        agg_data = df[cat_col].value_counts()

    if len(agg_data) > top_n:
        top_slice = agg_data.head(top_n)
        other_sum = agg_data.iloc[top_n:].sum()
        top_slice["Other"] = other_sum
        plot_data = top_slice
    else:
        plot_data = agg_data

    labels = plot_data.index.astype(str).tolist()
    values = plot_data.values

    palette = sns.color_palette("Blues_r", len(labels))
    explode = [0.05 if i == 0 else 0.0 for i in range(len(labels))]

    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=140,
        colors=palette,
        explode=explode,
        wedgeprops=dict(width=0.6, edgecolor="#FFFFFF", linewidth=2),
        pctdistance=0.75,
    )

    for autotext in autotexts:
        autotext.set_color("#212529")
        autotext.set_fontsize(9)
        autotext.set_fontweight("bold")

    ax.set_title(title, pad=15)
    fig.tight_layout()
    return fig


def plot_histogram(
    df: pd.DataFrame,
    col: str,
    bins: int = 30,
    kde: bool = True,
    show_mean_median: bool = True,
    title: str = "Distribution Histogram",
    color: str = "#29B6F6",
    figsize: Tuple[int, int] = (10, 5),
) -> plt.Figure:
    """
    Plots frequency distribution with optional Kernel Density Estimate (KDE) and statistical markers.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    data = df[col].dropna()
    sns.histplot(data, bins=bins, kde=kde, color=color, edgecolor="#FFFFFF", ax=ax, alpha=0.65)

    if show_mean_median and len(data) > 0:
        mean_v = float(data.mean())
        median_v = float(data.median())
        ax.axvline(mean_v, color="#D32F2F", linestyle="--", linewidth=1.8, label=f"Mean: {mean_v:,.2f}")
        ax.axvline(median_v, color="#388E3C", linestyle="-.", linewidth=1.8, label=f"Median: {median_v:,.2f}")
        ax.legend(frameon=True, facecolor="#FFFFFF")

    ax.set_title(title, pad=15)
    ax.set_xlabel(col)
    ax.set_ylabel("Frequency")
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
    fig.tight_layout()
    return fig


def plot_scatter(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    hue_col: Optional[str] = None,
    title: str = "Scatter Plot",
    alpha: float = 0.65,
    figsize: Tuple[int, int] = (10, 5),
) -> plt.Figure:
    """
    Plots bivariate relationship between two numeric columns.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    # Sample if dataset is very large to avoid browser rendering lag
    plot_df = df[[x_col, y_col] + ([hue_col] if hue_col else [])].dropna()
    if len(plot_df) > 10000:
        plot_df = plot_df.sample(n=10000, random_state=42)

    sns.scatterplot(
        data=plot_df,
        x=x_col,
        y=y_col,
        hue=hue_col,
        alpha=alpha,
        palette="viridis" if hue_col else None,
        color="#1E88E5" if not hue_col else None,
        edgecolor="#FFFFFF",
        linewidth=0.5,
        ax=ax,
    )

    ax.set_title(title, pad=15)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f}"))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
    if hue_col:
        ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, facecolor="#FFFFFF")
    fig.tight_layout()
    return fig


def plot_boxplot(
    df: pd.DataFrame,
    num_col: str,
    cat_col: Optional[str] = None,
    top_n: int = 8,
    title: str = "Box Plot Distribution",
    figsize: Tuple[int, int] = (10, 5),
) -> plt.Figure:
    """
    Plots distribution, medians, quartiles, and outliers.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    if cat_col and cat_col in df.columns:
        top_cats = df[cat_col].value_counts().head(top_n).index
        plot_df = df[df[cat_col].isin(top_cats)]
        sns.boxplot(
            data=plot_df,
            x=cat_col,
            y=num_col,
            palette="Blues_r",
            ax=ax,
            fliersize=3,
            linewidth=1.2,
        )
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right", rotation_mode="anchor")
    else:
        sns.boxplot(
            y=df[num_col].dropna(),
            color="#42A5F5",
            ax=ax,
            fliersize=3,
            linewidth=1.2,
        )

    ax.set_title(title, pad=15)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(
    corr_matrix: pd.DataFrame,
    title: str = "Correlation Heatmap",
    cmap: str = "Blues",
    annot: bool = True,
    figsize: Tuple[int, int] = (8, 6),
) -> plt.Figure:
    """
    Renders correlation matrix as an annotated heatmap.
    """
    _apply_light_theme()
    fig, ax = plt.subplots(figsize=figsize)

    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))

    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=annot,
        fmt=".2f",
        cmap=cmap,
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        linewidths=1,
        linecolor="#FFFFFF",
        cbar_kws={"shrink": 0.8, "label": "Correlation Coefficient"},
        ax=ax,
    )

    ax.set_title(title, pad=15)
    fig.tight_layout()
    return fig


def fig_to_bytes(fig: plt.Figure, dpi: int = 300, format: str = "png") -> bytes:
    """
    Converts a Matplotlib Figure into raw byte stream for downloading.
    """
    buf = io.BytesIO()
    fig.savefig(buf, format=format, dpi=dpi, bbox_inches="tight")
    buf.seek(0)
    return buf.getvalue()


def save_figure_to_disk(fig: plt.Figure, filepath: Union[str, Path], dpi: int = 300) -> str:
    """
    Saves figure to disk at specified path.
    """
    p = Path(filepath)
    p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(p), format="png", dpi=dpi, bbox_inches="tight")
    return str(p)
