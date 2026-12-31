# Data Pilot — Painel de Vendas e Chat com IA

Aplicação de análise de vendas unindo preparação de dados em `pandas`, cálculo de métricas, painel interativo em **Streamlit + Plotly** e um chat conectado ao **OpenRouter** com **Tool Calling** (sem framework de agentes).

> **Princípio central:** o Python calcula, a IA apenas escolhe a ferramenta certa e explica os resultados em linguagem natural.

Os dados partem da base [`data/raw/sales.csv`](data/raw/sales.csv) (500 pedidos de uma loja com produto, categoria, cliente, cidade, canal, quantidade, preço unitário e status), padronizada e salva em [`data/processed/sales_clean.csv`](data/processed/sales_clean.csv) (`sep=';'` e `decimal=','`).

---

## Estrutura do Projeto

```text
data_pilot/
├── assets/
│   ├── painel.png                # Print do painel de vendas
│   └── chat.png                  # Print da conversa com os dados
├── data/
│   ├── raw/
│   │   └── sales.csv             # Base original de vendas
│   └── processed/
│       └── sales_clean.csv       # Base limpa gerada pelo pré-processamento
├── src/
│   ├── __init__.py
│   ├── configs.py                # Caminhos do projeto e variáveis de ambiente (.env)
│   ├── data_traker.py            # Limpeza, filtros e cálculo das métricas de negócio
│   ├── tool.py                   # Definição (JSON Schema) das ferramentas para o LLM
│   ├── chat.py                   # Integração com OpenRouter e loop de Tool Calling
│   └── painel.py                 # Interface Streamlit (Painel de Vendas + Chat)
├── main.py                       # Ponto de entrada da aplicação Streamlit
├── .env.example                  # Modelo de variáveis de ambiente
├── requirements.txt              # Dependências do projeto
└── README.md
```

---

## Ferramentas Disponíveis para o Agente

No menu **💬 Chat com os Dados**, o modelo escolhe automaticamente qual função Python acionar e com quais filtros:

| Ferramenta | Descrição | Principais Parâmetros |
| :--- | :--- | :--- |
| `consultar_metricas` | Calcula receita total, pedidos concluídos, itens vendidos, ticket médio, clientes únicos, receita média por cliente, taxa de conversão e taxa de cancelamento. | `category`, `location`, `canal`, `products`, `months`, `start_date`, `end_date`, `status`, `client` |
| `consultar_receita_mensal` | Retorna a evolução mensal da receita (pedidos concluídos) ordenada cronologicamente. | `category`, `start_date`, `end_date` |
| `consultar_top_cidades` | Lista as *N* cidades que mais faturaram (receita e pedidos concluídos). | `n`, `category`, `start_date`, `end_date` |
| `consultar_ranking_vendas` | Gera ranking de receita, pedidos e itens agrupado por dimensão. | `dimensao` (`categoria`, `canal`, `produto`, `cidade`), `n`, `category`, `location`, `canal`, `start_date`, `end_date` |

---

## Melhorias Implementadas

- **Nova métrica:** **Receita Média por Cliente** (no painel e disponível via chat).
- **Novo gráfico:** **Top 5 Cidades por Receita** em barras horizontais no Plotly.
- **Filtros e ferramentas parametrizadas:** filtros adicionais no painel (Cidade, Canal, Período, Preço Unitário e Receita com operador `≥`, `≤` ou `=`) e ferramentas com múltiplos parâmetros dinâmicos no chat (incluindo período de datas e rankings por dimensão), com fallback automático para `ALTERNATIVE_MODEL` em caso de instabilidade de modelo gratuito.
- **Documentação de portfólio:** README estruturado com arquitetura em camadas e guia completo de execução.

---

## Possíveis Melhorias

- Adicionar testes automatizados;
- Aumentar o volume de dados;
- Integrar com banco de dados e manter cache de métricas em memória.

---

## Como Executar

### 1. Criar ambiente virtual e instalar dependências
```bash
cd data_pilot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente
Copie o arquivo de exemplo e preencha com sua chave do [OpenRouter](https://openrouter.ai/):
```bash
cp .env.example .env
```

```env
OPENROUTER_API_KEY=sua_chave_openrouter_aqui
DEFAULT_MODEL=google/gemma-4-26b-a4b-it:free
ALTERNATIVE_MODEL=openrouter/free
```

### 3. Pré-processamento dos dados (opcional — o app gera automaticamente se não existir)
```bash
python src/data_traker.py
```

### 4. Executar a aplicação
```bash
streamlit run main.py
```

---

## Prints da Aplicação

### Painel de Vendas (filtro aplicado: Belo Horizonte)

![Painel de Vendas — Data Pilot](assets/painel.png)

### Chat com os Dados (mesma consulta validada pelo agente)

![Chat com os Dados — Data Pilot](assets/chat.png)




