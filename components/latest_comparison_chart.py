import pandas as pd
import plotly.express as px
import streamlit as st

ROW_HEIGHT = 58
BAR_WIDTH = 0.55


def render_latest_comparison_chart(
    dataframe: pd.DataFrame,
) -> None:
    st.markdown("---")
    st.subheader("📊 Comparativo da Última Coleta")

    latest_collection = (
        dataframe
        .sort_values("collectionDate")
        .groupby(
            ["store", "model"],
            as_index=False,
        )
        .tail(1)
        .sort_values(
            "price",
            ascending=True,
        )
        .reset_index(drop=True)
    )

    if latest_collection.empty:
        st.info(
            "Nenhuma coleta disponível "
            "para comparação."
        )
        return

    latest_collection["priceLabel"] = (
        latest_collection["price"]
        .map(_format_brl)
    )

    latest_collection["modelLabel"] = (
        latest_collection["model"]
        .map(_truncate_model)
    )

    # posição única por linha: evita barras fundidas quando dois
    # nomes truncados ficam iguais; 0 = mais barato (fica embaixo)
    latest_collection["rowKey"] = range(len(latest_collection))

    product_count = len(latest_collection)

    figure = px.bar(
        latest_collection,
        x="price",
        y="rowKey",
        color="store",
        orientation="h",
        text="priceLabel",  # px distribui o texto certo por trace
        custom_data=[
            "model",
            "store",
            "priceLabel",
            "collectionDate",
        ],
        labels={
            "price": "Preço atual",
            "store": "Loja",
        },
        template="plotly_dark",
    )

    figure.update_traces(
        width=BAR_WIDTH,
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{customdata[0]}</b>"
            "<br>🏪 %{customdata[1]}"
            "<br>💰 %{customdata[2]}"
            "<br>📅 %{customdata[3]|%d/%m/%Y %H:%M}"
            "<extra></extra>"
        ),
    )

    # nome do produto acima da barra, usando a largura toda
    for row in latest_collection.itertuples():
        figure.add_annotation(
            x=0,
            xref="paper",
            xanchor="left",
            y=row.rowKey,
            yref="y",
            yanchor="bottom",
            yshift=ROW_HEIGHT * BAR_WIDTH / 2 + 2,
            text=row.modelLabel,
            showarrow=False,
            font={"size": 12},
        )

    figure.update_xaxes(
        title=None,
        showticklabels=False,  # o valor já está no rótulo da barra
        showgrid=True,
        gridcolor="rgba(255,255,255,0.08)",
        zeroline=False,
        fixedrange=True,
        range=[0, latest_collection["price"].max() * 1.35],
    )

    figure.update_yaxes(
        title=None,
        visible=False,
        fixedrange=True,
    )

    figure.update_layout(
        height=product_count * ROW_HEIGHT + 90,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.0,
            "x": 0,
            "title_text": "",
        },
        margin={
            "l": 8,
            "r": 8,
            "t": 50,
            "b": 8,
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "size": 12,
        },
    )

    st.caption(
        f"📦 {product_count} produto(s) "
        "comparados pela coleta mais recente"
    )

    st.plotly_chart(
        figure,
        width="stretch",
        config={
            "displaylogo": False,
            "displayModeBar": False,
            "responsive": True,
            "scrollZoom": False,
        },
    )


def _truncate_model(
    model: str,
    limit: int = 46,
) -> str:
    model = str(model).strip()

    if len(model) <= limit:
        return model

    return (
        model[: limit - 1].rstrip()
        + "…"
    )


def _format_brl(
    value: float,
) -> str:
    formatted = f"{value:,.2f}"

    formatted = (
        formatted
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )

    return f"R$ {formatted}"