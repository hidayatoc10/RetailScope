"""Grafik Plotly dengan gaya konsisten dan label bahasa Indonesia."""
import plotly.express as px
import plotly.graph_objects as go

from src.utils import format_month

NAVY = "#17233C"
BLUE = "#2563EB"
GREEN = "#119B7B"
AMBER = "#E8A341"


def _style(fig: go.Figure, height: int = 350) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=12, r=16, t=22, b=22),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", color=NAVY, size=12),
        xaxis=dict(showgrid=True, gridcolor="#E9EEF5", zeroline=False),
        yaxis=dict(showgrid=True, gridcolor="#E9EEF5", zeroline=False),
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
        showlegend=False,
    )
    return fig


def trend_chart(monthly):
    fig = go.Figure()
    labels = [format_month(value) for value in monthly["bulan"]]
    step = 2 if len(monthly) > 8 else 1
    fig.add_trace(go.Scatter(
        x=monthly["bulan"], y=monthly["nilai_penjualan_gbp"], mode="lines+markers",
        line=dict(color=BLUE, width=3), marker=dict(size=7, color=BLUE),
        fill="tozeroy", fillcolor="rgba(37,99,235,0.09)",
        customdata=labels,
        hovertemplate="%{customdata}<br>Penjualan bruto: £%{y:,.2f}<extra></extra>",
    ))
    fig.update_yaxes(title="GBP", tickprefix="£", tickformat="~s")
    fig.update_xaxes(title=None, tickvals=monthly["bulan"].iloc[::step], ticktext=labels[::step], tickangle=-35)
    return _style(fig)


def invoice_chart(monthly):
    labels = [format_month(value) for value in monthly["bulan"]]
    step = 2 if len(monthly) > 8 else 1
    fig = px.bar(monthly, x="bulan", y="jumlah_invoice", color_discrete_sequence=[BLUE])
    fig.update_traces(customdata=labels, hovertemplate="%{customdata}<br>Invoice unik: %{y:,}<extra></extra>")
    fig.update_xaxes(title=None, tickvals=monthly["bulan"].iloc[::step], ticktext=labels[::step], tickangle=-35)
    fig.update_yaxes(title="Invoice unik")
    return _style(fig)


def product_chart(table, metric="units"):
    plot = table.copy().sort_values(metric)
    plot["label"] = plot["Description"].str.slice(0, 26) + " · " + plot["StockCode"]
    fig = px.bar(plot, x=metric, y="label", orientation="h", color_discrete_sequence=[BLUE],
                 custom_data=["Description", "StockCode"])
    unit = "£" if metric == "nilai_penjualan_gbp" else ""
    fig.update_traces(hovertemplate="%{customdata[0]}<br>Kode: %{customdata[1]}<br>" +
                      ("Penjualan bruto: £%{x:,.2f}" if unit else "Unit: %{x:,.0f}") + "<extra></extra>")
    fig.update_xaxes(title="Nilai penjualan (GBP)" if unit else "Unit terjual", tickprefix=unit)
    fig.update_yaxes(title=None)
    return _style(fig, 390)


def country_chart(table, limit=10):
    plot = table.head(limit).sort_values("nilai_penjualan_gbp")
    fig = px.bar(plot, x="nilai_penjualan_gbp", y="Country", orientation="h", color_discrete_sequence=[GREEN])
    fig.update_traces(hovertemplate="%{y}<br>Penjualan bruto: £%{x:,.2f}<extra></extra>")
    fig.update_xaxes(title="Nilai penjualan (GBP)", tickprefix="£", tickformat="~s")
    fig.update_yaxes(title=None)
    return _style(fig, 390)


def quality_chart(raw_rows, valid_rows, excluded_rows):
    fig = go.Figure(go.Bar(
        x=["Data mentah", "Penjualan valid", "Dikecualikan"],
        y=[raw_rows, valid_rows, excluded_rows],
        marker_color=[NAVY, GREEN, AMBER],
        text=[f"{v:,}" for v in (raw_rows, valid_rows, excluded_rows)],
        textposition="outside",
        hovertemplate="%{x}: %{y:,} baris<extra></extra>",
    ))
    fig.update_yaxes(title="Jumlah baris")
    return _style(fig, 320)
