# Dados com Python e IA (2026)

Repositório com os desafios e projetos desenvolvidos  durantes os estudos de ** Dados com Python e IA**.

---

## Desafios e Projetos

| # | Projeto | Descrição | Principais Tecnologias |
| :-: | :--- | :--- | :--- |
| 1 | [Detecção de Fraude em Cartão de Crédito](anomaly_credit/README.md) | Classificação de transações de cartão de crédito em cenário altamente desbalanceado comparando Regressão Logística e modelos baseados em árvores de decisão (**Random Forest** e **XGBoost**), com ajuste de limiar de decisão e explicabilidade via **SHAP**. | Python, Pandas, Scikit-learn, XGBoost, Imbalanced-learn, SHAP |
| 2 | [Data Pilot — Painel de Vendas e Chat com IA](data_pilot/README.md) | Painel interativo de vendas em Streamlit + Plotly com limpeza/métricas em `pandas` e chat conectado ao **OpenRouter** via *Tool Calling* (o Python calcula e o modelo escolhe as ferramentas para responder). | Python, Pandas, Streamlit, Plotly, OpenRouter |

---

## Estrutura do Repositório

Cada desafio está organizado em sua própria pasta, contendo:
- `README.md` com contexto, metodologia, resultados e instruções de execução;
- Notebooks/scripts da solução;
- `requirements.txt` com as dependências específicas do projeto.
