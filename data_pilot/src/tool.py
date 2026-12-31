import pandas as pd
from decimal import Decimal

# Ferramentas para auxiliar o modelo a responder perguntas

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "consultar_metricas",
            "description": (
                "Calcula métricas de vendas em Python: receita total, pedidos concluídos, "
                "itens vendidos, ticket médio, clientes únicos, receita média por cliente, "
                "taxa de conversão e taxa de cancelamento. Aceita filtros opcionais."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Categoria de produto (ex.: 'Eletrônicos', 'Acessórios').",
                    },
                    "location": {
                        "type": "string",
                        "description": "Cidade da venda (ex.: 'São Paulo', 'Porto Alegre').",
                    },
                    "canal": {
                        "type": "string",
                        "description": "Canal de venda (ex.: 'site', 'aplicativo', 'marketplace', 'loja física').",
                    },
                    "products": {
                        "type": "string",
                        "description": "Nome do produto (ex.: 'Notebook Pulse 14').",
                    },
                    "months": {
                        "type": "string",
                        "description": "Mês específico no formato YYYY-MM (ex.: '2025-12').",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Data inicial do período no formato YYYY-MM-DD (ex.: '2025-01-01').",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Data final do período no formato YYYY-MM-DD (ex.: '2025-03-31').",
                    },
                    "status": {
                        "type": "string",
                        "enum": ["concluido", "cancelado"],
                        "description": "Status específico do pedido. Omita para usar a regra padrão (vendas concluídas + taxa de cancelamento).",
                    },
                    "client": {
                        "type": "string",
                        "description": "ID do cliente (ex.: 'CLI-019').",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_receita_mensal",
            "description": (
                "Retorna a série histórica da receita mensal (pedidos concluídos) ordenada cronologicamente, "
                "útil para identificar melhor/pior mês, tendência ou evolução ao longo do ano."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Categoria opcional para filtrar a evolução mensal.",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Data inicial opcional (YYYY-MM-DD).",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Data final opcional (YYYY-MM-DD).",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_top_cidades",
            "description": (
                "Retorna o ranking das N cidades que mais faturaram (receita e quantidade de pedidos concluídos)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {
                        "type": "integer",
                        "description": "Quantidade de cidades no ranking (padrão: 5).",
                    },
                    "category": {
                        "type": "string",
                        "description": "Categoria opcional para filtrar o ranking.",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Data inicial opcional (YYYY-MM-DD).",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Data final opcional (YYYY-MM-DD).",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_ranking_vendas",
            "description": (
                "Retorna o ranking de receita, pedidos concluídos e itens vendidos agrupado por "
                "categoria, canal, produto ou cidade."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "dimensao": {
                        "type": "string",
                        "enum": ["categoria", "canal", "produto", "cidade"],
                        "description": "Dimensão de agrupamento do ranking.",
                    },
                    "n": {
                        "type": "integer",
                        "description": "Quantidade máxima de itens no ranking (padrão: 5).",
                    },
                    "category": {
                        "type": "string",
                        "description": "Filtro opcional de categoria.",
                    },
                    "location": {
                        "type": "string",
                        "description": "Filtro opcional de cidade.",
                    },
                    "canal": {
                        "type": "string",
                        "description": "Filtro opcional de canal.",
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Data inicial opcional (YYYY-MM-DD).",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Data final opcional (YYYY-MM-DD).",
                    },
                },
                "required": ["dimensao"],
            },
        },
    },
]


def json_default(value):
    if isinstance(value, pd.DataFrame):
        return value.to_dict(orient="records")
    if isinstance(value, Decimal):
        return float(value)
    return str(value)