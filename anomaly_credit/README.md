# Detecção de Fraude em Cartão de Crédito — Santander Bootcamp

Projeto desenvolvido para o Desafio de Projeto do **Santander Bootcamp**, cobrindo preparação de dados, comparação de modelos de classificação em cenário altamente desbalanceado, ajuste de limiar de decisão e explicabilidade com **SHAP**.

Notebook completo: [`anolamy_credit.ipynb`](anolamy_credit.ipynb)

---

O conjunto de dados ([`creditcard.csv`](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv)) reúne **284.807 transações reais** de cartão de crédito (`V1`–`V28` anonimizadas via PCA, além de `Time`, `Amount` e `Class`), sendo apenas **492 fraudes (~0,17%)**.

Em cenários assim, a **acurácia engana**: prever sempre "não fraude" gera **99,83% de acurácia** sem detectar nenhuma fraude. Até a curva **ROC** tende a ser excessivamente otimista, pois o enorme volume de transações legítimas dilui a taxa de falsos positivos. Por isso, a avaliação priorizou:
- **Recall (Fraude):** fração das fraudes reais capturadas;
- **Precision (Fraude):** fração dos alertas gerados que são fraudes de fato (controle de falsos alarmes);
- **F1-Score** e **PR-AUC (Average Precision):** equilíbrio real entre *precision* e *recall* na classe minoritária.

---

## 2. Preparação dos Dados

1. **Integridade e duplicatas:** verificou-se ausência de valores `NaN` e foram removidas **1.081 linhas duplicadas** (`1.062` legítimas e `19` fraudes), restando **283.726** transações (`473` fraudes — **0,1667%**).
2. **Feature Engineering:** criação de `Amount_log = np.log1p(Amount)` para comprimir a forte assimetria de valores e remoção da coluna `Amount` original (evitando colinearidade).
3. **Split estratificado (70/30):** divisão com `stratify=y` garantindo a mesma proporção de fraudes em treino (`198.608` linhas / `331` fraudes) e teste (`85.118` linhas / `142` fraudes).
4. **Escalonamento sem *data leakage*:** `StandardScaler` aplicado em `Time` e `Amount_log` com `fit_transform` **apenas no treino** e `transform` no teste.

---

## 3. Comparação entre os Modelos (Classe Fraude = `1`)

Todos os modelos foram avaliados sobre o **mesmo conjunto de teste desbalanceado (`85.118` transações / `142` fraudes)**:

| Modelo | Recall | Precision | F1-Score | PR-AUC (AP) | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **XGBoost** (`scale_pos_weight ≈ 599`) | 78,9% | **94,9%** | **0,86** | **0,8298** | 0,9735 |
| **Random Forest** (`class_weight="balanced"`) | 81,7% | 83,5% | 0,83 | 0,8223 | 0,9707 |
| **Logistic Regression** (`class_weight="balanced"`, limiar `0.50`) | **88,7%** | 6,8% | 0,13 | 0,7552 | 0,9769 |
| *Logistic Regression (limiar `0.90`)* | *83,0%* | *34,0%* | *0,48* | *0,7552* | *0,9769* |

> Na Regressão Logística também foram testados **SMOTE** (`Recall 89,4%` / `Precision 6,3%` / `F1 0,12`) e **Undersampling** (`Recall 88,7%` / `Precision 6,1%` / `F1 0,11`), sem ganho relevante de *precision*.

**Escolha do modelo:** o **XGBoost** entregou o melhor equilíbrio geral (**F1 = 0,86** e **PR-AUC = 0,83**), com **94,9% de precisão** nos alertas mantendo quase **79% de recall**.

---

## 4. Limiar de Decisão e Explicabilidade (SHAP)

- **Limiar de decisão:** na Regressão Logística (`class_weight="balanced"`), o limiar padrão `0.50` gerou excesso de falsos positivos (`precision = 6,8%`). Testando limiares (`0.30`, `0.60`, `0.90`), o corte em **`0.90`** elevou a *precision* para **34%** e o **F1** para **0,48** mantendo **83% de recall**. No **XGBoost** (modelo escolhido), o limiar padrão **`0.50`** já atingiu excelente equilíbrio (`Recall 78,9%` e `Precision 94,9%`), sendo mantido como referência — deixando o ajuste fino futuro vinculado ao custo real de negócio.
- **O que o SHAP mostrou (Beeswarm no XGBoost):**
  - **`V14`, `V12` e `V4`** lideram o impacto nas previsões.
  - Em **`V14` e `V12`**, valores baixos empurram fortemente a previsão para **fraude** (SHAP > `+8`), enquanto valores altos empurram para **não fraude**.
  - Em **`V4`**, o padrão é inverso: valores altos aumentam a chance de fraude.
  - Em **`Amount_log`**, compras de menor valor tendem a empurrar para fraude (padrão consistente com testes de cartão), mas com baixo impacto geral (valores SHAP concentrados próximos de zero).

---

## 5. O que Mudou em Relação à Abordagem da Expert

- **Remoção de duplicatas antes do split:** exclusão das `1.081` transações duplicadas (incluindo `19` fraudes) para evitar vazamento entre treino e teste.
- **Prevenção de *data leakage* e colinearidade:** aplicação do `StandardScaler` em `Time` e `Amount_log` exclusivamente após o `train_test_split` (`fit` apenas no treino) e descarte de `Amount` original após gerar `Amount_log`.
- **Exploração extra de balanceamento no baseline:** além de `class_weight="balanced"`, foram comparados **SMOTE** (*oversampling*) e **RandomUnderSampler** (*undersampling*) na Regressão Logística sobre o mesmo conjunto de teste original.
- **Padronização justa entre árvores:** split estratificado **70/30** com validação explícita das proporções (`Raw`/`Train`/`Test`), cálculo dinâmico de `scale_pos_weight` sobre `y_train` e comparação direta entre Random Forest e XGBoost sem *tuning* extensivo em nenhum dos dois.

---

## Como Executar

### Pré-requisitos
- Python 3.12+ (ambiente testado em Python 3.14)

### Instalação
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
