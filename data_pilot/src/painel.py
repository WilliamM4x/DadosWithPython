import streamlit as st
import plotly.express as px

try:
    from src import data_traker as dt
    from src.chat import ask_openrouter
    from src.configs import PROCESSED_DATA, RAW_DATA
except ModuleNotFoundError:
    import data_traker as dt
    from chat import ask_openrouter
    from configs import PROCESSED_DATA, RAW_DATA


OPERADORES = {
    "Sem filtro": None,
    "Maior ou igual (≥)": "maior",
    "Menor ou igual (≤)": "menor",
    "Igual (=)": "igual",
}


def format_brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def load():
    if not PROCESSED_DATA.exists():
        dt.preprocess_sales(RAW_DATA, PROCESSED_DATA)
    return dt.load_clean_data(PROCESSED_DATA)


def render_painel(dados):
    st.title("📊 Data Pilot — Painel de Vendas")

    with st.sidebar:
        st.divider()
        st.subheader(":material/tune: Controle")
        st.caption("Filtre a visualização")

        categories = st.pills(
            "Categorias",
            sorted(dados["categoria"].unique()),
            key="categories",
            width="stretch",
            selection_mode="multi",
        )

        status_options = sorted(dados["status"].unique())
        status = st.multiselect(
            "Status",
            status_options,
            default=status_options,
        )

        meses = sorted(dados["mes"].unique())
        mes_inicio, mes_fim = st.select_slider(
            "Período (Mês)",
            options=meses,
            value=(meses[0], meses[-1]),
        )

        cidade = st.multiselect(
            "Cidade",
            sorted(dados["cidade"].unique()),
            key="cidade",
            width="stretch",
        )

        canal = st.multiselect(
            "Canal",
            sorted(dados["canal"].unique()),
            key="canal",
            width="stretch",
        )

        st.divider()
        price_op_label = st.selectbox(
            "Operador — Preço Unitário",
            list(OPERADORES.keys()),
            key="price_op",
        )
        price_value = st.slider(
            "Preço Unitário (R$)",
            min_value=float(dados["preco_unitario"].min()),
            max_value=float(dados["preco_unitario"].max()),
            value=float(dados["preco_unitario"].min()),
            disabled=(OPERADORES[price_op_label] is None),
        )

        receita_op_label = st.selectbox(
            "Operador — Receita do Pedido",
            list(OPERADORES.keys()),
            key="receita_op",
        )
        receita_value = st.slider(
            "Receita do Pedido (R$)",
            min_value=float(dados["receita"].min()),
            max_value=float(dados["receita"].max()),
            value=float(dados["receita"].min()),
            disabled=(OPERADORES[receita_op_label] is None),
        )

    # Aplica os filtros em cascata usando as funções do data_traker
    df_filtrado = dados.copy()

    if canal:
        df_filtrado = dt.filter_by_canal(canal, df_filtrado, reference_df=dados)

    if cidade:
        df_filtrado = dt.filter_by_location(cidade, df_filtrado, reference_df=dados)

    if categories:
        df_filtrado = dt.filter_by_category(categories, df_filtrado, reference_df=dados)

    if status:
        df_filtrado = dt.filter_status(status, df_filtrado, reference_df=dados)

    meses_selecionados = [m for m in meses if mes_inicio <= m <= mes_fim]
    df_filtrado = dt.filter_months(meses_selecionados, df_filtrado)

    price_op = OPERADORES[price_op_label]
    if price_op is not None:
        df_filtrado = dt.filter_by_price(price_value, df_filtrado, operator=price_op)

    receita_op = OPERADORES[receita_op_label]
    if receita_op is not None:
        df_filtrado = dt.filter_by_receita(receita_value, df_filtrado, operator=receita_op)

    if df_filtrado.empty:
        st.warning("Nenhum pedido encontrado para os filtros selecionados.")
        return

    # Métricas calculadas no Python (pedidos concluídos + taxas no recorte)
    status_param = status if len(status) == 1 and status[0] != "concluido" else None
    resumo = dt.metrics(df_filtrado, status=status_param)

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita Total", format_brl(resumo["receita"]))
    col2.metric("Pedidos Concluídos", f'{resumo["total_order"]}')
    col3.metric("Ticket Médio", format_brl(resumo["ticket_medio"]))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes Únicos", f'{resumo["unique_clients"]}')
    col5.metric("Receita Média / Cliente", format_brl(resumo["receita_media_por_cliente"]))
    col6.metric("Taxa de Cancelamento", f'{resumo["rate_canceling"]:.1f}%'.replace(".", ","))

    st.divider()

    # Gráficos gerados a partir das funções de agregação do data_traker
    df_mes = dt.receita_por_mes(df_filtrado)
    df_cidades = dt.top_cidades_por_receita(df_filtrado, n=5)

    g1, g2 = st.columns(2)

    with g1:
        st.subheader("Receita por Mês (Pedidos Concluídos)")
        if df_mes.empty:
            st.info("Sem pedidos concluídos neste recorte.")
        else:
            fig_mes = px.line(
                df_mes,
                x="mes",
                y="receita",
                markers=True,
                labels={"mes": "Mês", "receita": "Receita (R$)"},
            )
            fig_mes.update_layout(hovermode="x unified")
            st.plotly_chart(fig_mes, width="stretch")

    with g2:
        st.subheader("Top 5 Cidades por Receita")
        if df_cidades.empty:
            st.info("Sem pedidos concluídos neste recorte.")
        else:
            fig_cidades = px.bar(
                df_cidades.sort_values("receita", ascending=True),
                x="receita",
                y="cidade",
                orientation="h",
                text_auto=".2s",
                hover_data=["pedidos"],
                labels={"cidade": "Cidade", "receita": "Receita (R$)", "pedidos": "Pedidos"},
            )
            st.plotly_chart(fig_cidades, width="stretch")


def data_chat(dados):
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p {font-size: 1.05rem; line-height: 1.6;}
        [data-testid="stChatInput"] textarea {font-size: 1.05rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("💬 Data Pilot — Conversa com os Dados", anchor=False)
    st.caption(
        "Pergunte em português sobre receita, pedidos, ticket médio, cidades, categorias ou períodos. "
        "O modelo escolhe a função Python certa para calcular os números."
    )

    messages = st.session_state.setdefault("data_chat_messages", [])

    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.markdown(message["content"])

    if question := st.chat_input(
        "Ex.: Qual foi a receita de Eletrônicos em São Paulo no 1º trimestre?",
        submit_mode="disable",
    ):
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            with st.spinner("Consultando..."):
                resposta, _ = ask_openrouter(question, dados, history=messages)
            st.markdown(resposta)

        messages.append({"role": "user", "content": question})
        messages.append(
            {
                "role": "assistant",
                "content": resposta,
                "avatar": ":material/smart_toy:",
            }
        )


def main():
    st.set_page_config(
        page_title="Data Pilot",
        page_icon="📊",
        layout="wide",
    )
    dados = load()

    with st.sidebar:
        pagina = st.radio("Navegação", ["📊 Painel", "💬 Chat com os Dados"])

    if pagina == "📊 Painel":
        render_painel(dados)
    else:
        data_chat(dados)


if __name__ == "__main__":
    main()

