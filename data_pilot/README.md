# Data Pilot — Painel de Vendas em Python

Aplicação de análise de vendas, com preparação de dados em `pandas`, cálculo de métricas de negócio e painel interativo em **Streamlit + Plotly**.

Os dados partem da base [`data/raw/sales.csv`](data/raw/sales.csv) (500 pedidos de uma loja com produto, categoria, cliente, cidade, canal, quantidade, preço unitário e status), limpa e salva em [`data/processed/sales_clean.csv`](data/processed/sales_clean.csv) (`sep=';'` e `decimal=','`).

---

## Estrutura do Projeto

```text
data_pilot/
├── data/
│   ├── raw/
│   │   └── sales.csv             # Base original de vendas
│   └── processed/
│       └── sales_clean.csv       # Base limpa gerada pelo pré-processamento
├── src/
│   ├── configs.py                # Caminhos do projeto e variáveis de ambiente
│   ├── data_traker.py            # Carga, limpeza, filtros e cálculo de métricas
│   └── painel.py                 # Painel interativo (Streamlit + Plotly)
├── .env.example                  # Modelo de variáveis de ambiente
├── requirements.txt              # Dependências do projeto
└── README.md
```

---

## O que o Painel Entrega

- **KPIs (pedidos concluídos + taxas no recorte):** Receita Total, Pedidos Concluídos, Ticket Médio, Clientes Únicos, **Receita Média por Cliente** e Taxa de Cancelamento.
- **Gráficos (Plotly):** Receita por Mês e **Top 5 Cidades por Receita**.
- **Filtros na barra lateral:** Categoria, Status, Período (Mês), Preço Unitário e Receita do Pedido (com operador `≥`, `≤` ou `=`).

---

## Como Executar

### 1. Ambiente virtual e dependências
```bash
cd data_pilot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Pré-processamento dos dados (opcional — o painel também gera automaticamente)
```bash
python src/data_traker.py
```

### 3. Iniciar o painel
```bash
streamlit run src/painel.py
```
