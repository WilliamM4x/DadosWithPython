from pathlib import Path
import pandas as pd

try:
    from src import configs
except ModuleNotFoundError:
    import configs


def load_data(path, sep=',', decimal='.', encoding='utf-8', parse_dates=None):
    """Função para carga de dados CSV."""
    file_path = Path(path)

    if file_path.suffix.lower() != '.csv':
        raise ValueError('The path must end with .csv')
    if not file_path.exists():
        raise FileNotFoundError(f'The path does not exist: {file_path}')

    return pd.read_csv(
        file_path,
        sep=sep,
        decimal=decimal,
        encoding=encoding,
        parse_dates=parse_dates,
    )


def load_clean_data(path=configs.PROCESSED_DATA):
    """Carrega a base limpa no mesmo formato em que foi salva (sep=';', decimal=',')."""
    return load_data(
        path,
        sep=';',
        decimal=',',
        encoding='utf-8',
        parse_dates=['data'],
    )


def preprocess_sales(path_load=configs.RAW_DATA, path_save=configs.PROCESSED_DATA):
    """Função para pré-processamento de dados de vendas."""
    df_sales = load_data(path_load, sep=',', decimal='.', encoding='utf-8')

    df_sales['data'] = pd.to_datetime(df_sales['data'], errors='coerce')
    df_sales = df_sales.dropna()

    df_sales['mes'] = df_sales['data'].dt.to_period('M').astype(str)
    df_sales['status'] = df_sales['status'].str.strip().str.lower()

    df_sales = df_sales.drop_duplicates()

    df_sales['receita'] = df_sales['quantidade'] * df_sales['preco_unitario']

    output_path = Path(path_save)
    if output_path.suffix.lower() != '.csv':
        output_path = output_path / 'sales_clean.csv'

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_sales.to_csv(output_path, index=False, decimal=',', sep=';', encoding='utf-8')

    return output_path


def metrics(
    df_sales,
    status=None,
    months=None,
    start_date=None,
    end_date=None,
    products=None,
    quantity=None,
    price=None,
    receita=None,
    category=None,
    location=None,
    canal=None,
    client=None,
):
    """Aplica os filtros opcionais ao DataFrame e calcula as métricas de negócio."""
    df_filtered = df_sales.copy()

    if status is not None:
        df_filtered = filter_status(status, df_filtered, reference_df=df_sales)
    if months is not None:
        df_filtered = filter_months(months, df_filtered)
    if start_date is not None or end_date is not None:
        df_filtered = filter_date(start_date, end_date, df_filtered)
    if products is not None:
        df_filtered = filter_products(products, df_filtered, reference_df=df_sales)
    if quantity is not None:
        df_filtered = filter_by_quantity(quantity, df_filtered)
    if price is not None:
        df_filtered = filter_by_price(price, df_filtered)
    if receita is not None:
        df_filtered = filter_by_receita(receita, df_filtered)
    if category is not None:
        df_filtered = filter_by_category(category, df_filtered, reference_df=df_sales)
    if location is not None:
        df_filtered = filter_by_location(location, df_filtered, reference_df=df_sales)
    if canal is not None:
        df_filtered = filter_by_canal(canal, df_filtered, reference_df=df_sales)
    if client is not None:
        df_filtered = filter_by_client(client, df_filtered, reference_df=df_sales)

    # Taxas usam todos os pedidos do recorte (antes de restringir a concluídos)
    taxa_conversao = rate_convertion(df_filtered)
    taxa_cancelamento = rate_canceling(df_filtered)

    # Por padrão, métricas de vendas consideram apenas pedidos concluídos
    if status is None:
        df_concluidos = df_filtered[df_filtered['status'] == 'concluido'].copy()
    else:
        df_concluidos = df_filtered

    return {
        'total_order': total_order(df_concluidos),
        'total_productes': total_productes(df_concluidos),
        'unique_clients': unique_clients(df_concluidos),
        'receita': round(total_receita(df_concluidos), 2),
        'ticket_medio': round(ticket_medio(df_concluidos), 2),
        'receita_media_por_cliente': round(receita_media_por_cliente(df_concluidos), 2),
        'rate_convertion': round(taxa_conversao, 2),
        'rate_canceling': round(taxa_cancelamento, 2),
    }


# =========================== Métricas finais ===========================

def total_receita(df):
    """Retorna a receita total."""
    return float(df['receita'].sum())


def total_order(df):
    """Retorna a quantidade total de pedidos."""
    return int(df['pedido_id'].nunique())


def total_productes(df):
    """Retorna a quantidade total de itens vendidos."""
    return int(df['quantidade'].sum())


def unique_clients(df):
    """Retorna a quantidade de clientes únicos."""
    return int(df['cliente_id'].nunique())


def ticket_medio(df):
    """Retorna o ticket médio (receita total / total de pedidos)."""
    pedidos = total_order(df)
    return total_receita(df) / pedidos if pedidos else 0.0


def receita_media_por_cliente(df):
    """Retorna a receita média por cliente único."""
    clientes = unique_clients(df)
    return total_receita(df) / clientes if clientes else 0.0


def rate_convertion(df):
    """Retorna a taxa de conversão (% de pedidos concluídos)."""
    total_pedidos = df['pedido_id'].nunique()
    pedidos_concluidos = df[df['status'] == 'concluido']['pedido_id'].nunique()
    return (pedidos_concluidos / total_pedidos * 100) if total_pedidos else 0.0


def rate_canceling(df):
    """Retorna a taxa de cancelamento (% de pedidos cancelados)."""
    total_pedidos = df['pedido_id'].nunique()
    pedidos_cancelados = df[df['status'] == 'cancelado']['pedido_id'].nunique()
    return (pedidos_cancelados / total_pedidos * 100) if total_pedidos else 0.0


def receita_por_mes(df_sales, category=None, start_date=None, end_date=None):
    """Retorna a receita mensal (pedidos concluídos), ordenada cronologicamente."""
    df = df_sales.copy()
    if category is not None:
        df = filter_by_category(category, df)
    if start_date is not None or end_date is not None:
        df = filter_date(start_date, end_date, df)

    df = df[df['status'] == 'concluido']
    monthly = (
        df.groupby('mes', as_index=False)['receita']
        .sum()
        .sort_values('mes')
    )
    monthly['receita'] = monthly['receita'].round(2)
    return monthly


def top_cidades_por_receita(df_sales, n=5, category=None, start_date=None, end_date=None):
    """Retorna as top N cidades por receita (pedidos concluídos)."""
    df = df_sales.copy()
    if category is not None:
        df = filter_by_category(category, df)
    if start_date is not None or end_date is not None:
        df = filter_date(start_date, end_date, df)

    df = df[df['status'] == 'concluido']
    top_cities = (
        df.groupby('cidade', as_index=False)
        .agg(receita=('receita', 'sum'), pedidos=('pedido_id', 'nunique'))
        .sort_values('receita', ascending=False)
        .head(n)
    )
    top_cities['receita'] = top_cities['receita'].round(2)
    return top_cities


def ranking_vendas(
    df_sales,
    dimensao='categoria',
    n=5,
    category=None,
    location=None,
    canal=None,
    start_date=None,
    end_date=None,
):
    """Retorna o ranking de receita e pedidos concluídos agrupado por uma dimensão."""
    dimensoes_validas = {'categoria', 'cidade', 'canal', 'produto'}
    dim = dimensao.strip().lower()
    if dim not in dimensoes_validas:
        raise ValueError(
            f'Dimensão "{dimensao}" inválida. Opções: {sorted(dimensoes_validas)}'
        )

    df = df_sales.copy()
    if category is not None:
        df = filter_by_category(category, df, reference_df=df_sales)
    if location is not None:
        df = filter_by_location(location, df, reference_df=df_sales)
    if canal is not None:
        df = filter_by_canal(canal, df, reference_df=df_sales)
    if start_date is not None or end_date is not None:
        df = filter_date(start_date, end_date, df)

    df = df[df['status'] == 'concluido']
    ranking = (
        df.groupby(dim, as_index=False)
        .agg(
            receita=('receita', 'sum'),
            pedidos=('pedido_id', 'nunique'),
            itens=('quantidade', 'sum'),
        )
        .sort_values('receita', ascending=False)
        .head(n)
    )
    ranking['receita'] = ranking['receita'].round(2)
    return ranking


# =========================== Filtros ===========================

def _filter_text_column(df_sales, column, values, label, reference_df=None):
    """Filtra uma coluna textual aceitando um único valor ou lista (case-insensitive)."""
    ref = reference_df if reference_df is not None else df_sales

    if isinstance(values, (list, tuple, set)):
        targets = [str(v).strip().lower() for v in values]
    else:
        targets = [str(values).strip().lower()]

    if not targets:
        return df_sales.copy()

    if not ref.empty:
        ref_lower = ref[column].astype(str).str.lower()
        available_set = set(ref_lower.unique())
        invalid = [v for v in targets if v not in available_set]
        if invalid:
            raise ValueError(
                f'{label} {invalid} not found. Options: {list(ref[column].unique())}'
            )

    if df_sales.empty:
        return df_sales.copy()

    col_lower = df_sales[column].astype(str).str.lower()
    return df_sales[col_lower.isin(targets)].copy()


def filter_status(status, df_sales, reference_df=None):
    return _filter_text_column(df_sales, 'status', status, 'Status', reference_df=reference_df)


def filter_months(months, df_sales):
    if isinstance(months, (list, tuple, set)):
        return df_sales[df_sales['mes'].isin(months)].copy()
    return df_sales[df_sales['mes'] == str(months)].copy()


def filter_date(start_date, end_date, df_sales):
    dates = pd.to_datetime(df_sales['data'], errors='coerce')
    mask = pd.Series(True, index=df_sales.index)
    if start_date is not None:
        mask &= dates >= pd.to_datetime(start_date)
    if end_date is not None:
        mask &= dates <= pd.to_datetime(end_date)
    return df_sales[mask].copy()


def filter_products(product, df_sales, reference_df=None):
    return _filter_text_column(df_sales, 'produto', product, 'Product', reference_df=reference_df)


def filter_by_quantity(quantity, df_sales, operator=None):
    if operator == 'maior':
        return df_sales[df_sales['quantidade'] >= quantity].copy()
    if operator == 'menor':
        return df_sales[df_sales['quantidade'] <= quantity].copy()
    if operator in (None, 'igual'):
        return df_sales[df_sales['quantidade'] == quantity].copy()
    raise ValueError(f'Operator "{operator}" not found. Options: ("maior", "menor", "igual", None)')


def filter_by_price(price, df_sales, operator=None):
    if operator == 'maior':
        return df_sales[df_sales['preco_unitario'] >= price].copy()
    if operator == 'menor':
        return df_sales[df_sales['preco_unitario'] <= price].copy()
    if operator in (None, 'igual'):
        return df_sales[df_sales['preco_unitario'] == price].copy()
    raise ValueError(f'Operator "{operator}" not found. Options: ("maior", "menor", "igual", None)')


def filter_by_receita(receita, df_sales, operator=None):
    if operator == 'maior':
        return df_sales[df_sales['receita'] >= receita].copy()
    if operator == 'menor':
        return df_sales[df_sales['receita'] <= receita].copy()
    if operator in (None, 'igual'):
        return df_sales[df_sales['receita'] == receita].copy()
    raise ValueError(f'Operator "{operator}" not found. Options: ("maior", "menor", "igual", None)')


def filter_by_category(category, df_sales, reference_df=None):
    return _filter_text_column(df_sales, 'categoria', category, 'Category', reference_df=reference_df)


def filter_by_location(location, df_sales, reference_df=None):
    return _filter_text_column(df_sales, 'cidade', location, 'City', reference_df=reference_df)


def filter_by_canal(canal, df_sales, reference_df=None):
    return _filter_text_column(df_sales, 'canal', canal, 'Canal', reference_df=reference_df)


def filter_by_client(num_client, df_sales, reference_df=None):
    ref = reference_df if reference_df is not None else df_sales
    available = ref['cliente_id'].unique()
    client_str = str(num_client).strip().upper()
    if not client_str.startswith('CLI-'):
        client_str = f'CLI-{int(client_str):03d}'
    if client_str in set(available):
        return df_sales[df_sales['cliente_id'] == client_str].copy()
    raise ValueError(f'Client "{client_str}" not found. Options: {list(available)}')


def main():
    clean_path = preprocess_sales(configs.RAW_DATA, configs.PROCESSED_DATA)
    df = load_clean_data(clean_path)
    print(f'Base limpa salva em: {clean_path} ({len(df)} linhas)')
    print('Métricas gerais:', metrics(df))
    print('\nReceita por mês:\n', receita_por_mes(df).to_string(index=False))
    print('\nTop 5 cidades:\n', top_cidades_por_receita(df, n=5).to_string(index=False))


if __name__ == '__main__':
    main()
