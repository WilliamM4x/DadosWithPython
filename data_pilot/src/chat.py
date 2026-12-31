import json
import pandas as pd

try:
    from openrouter import OpenRouter
except ModuleNotFoundError:
    OpenRouter = None

try:
    from src import data_traker as dt
    from src.configs import ALTERNATIVE_MODEL, DEFAULT_MODEL, OPENROUTER_API_KEY
    from src.tool import TOOLS, json_default
except ModuleNotFoundError:
    import data_traker as dt
    from configs import ALTERNATIVE_MODEL, DEFAULT_MODEL, OPENROUTER_API_KEY
    from tool import TOOLS, json_default



def build_system_prompt(df_sales):
    categorias = ", ".join(sorted(df_sales["categoria"].unique()))
    cidades = ", ".join(sorted(df_sales["cidade"].unique()))
    canais = ", ".join(sorted(df_sales["canal"].unique()))
    data_min = pd.to_datetime(df_sales["data"]).min().strftime("%Y-%m-%d")
    data_max = pd.to_datetime(df_sales["data"]).max().strftime("%Y-%m-%d")

    return (
        "Você é o Data Pilot, um assistente analítico de vendas.\n"
        "Responda sempre em português do Brasil, de forma clara, objetiva e sem inventar dados.\n"
        "REGRA OBRIGATÓRIA: sempre use as ferramentas disponíveis para consultar métricas calculadas em Python. "
        "Nunca estime ou chute números.\n"
        "Formate valores em reais no padrão brasileiro (ex.: R$ 1.234,56) e percentuais com 1 casa decimal (ex.: 41,0%).\n"
        "Se o retorno da ferramenta não for suficiente ou indicar filtro inválido, explique claramente ao usuário.\n\n"
        f"Metadados da base de vendas ({data_min} a {data_max}):\n"
        f"- Categorias válidas: {categorias}\n"
        f"- Cidades válidas: {cidades}\n"
        f"- Canais válidos: {canais}"
    )


def execute_tool(tool_name, arguments, df_sales):
    """Executa localmente a função do data_traker solicitada pelo modelo."""
    args = {k: v for k, v in (arguments or {}).items() if v is not None and v != ""}

    try:
        if tool_name == "consultar_metricas":
            result = dt.metrics(df_sales, **args)
        elif tool_name == "consultar_receita_mensal":
            result = dt.receita_por_mes(df_sales, **args).to_dict(orient="records")
        elif tool_name == "consultar_top_cidades":
            result = dt.top_cidades_por_receita(df_sales, **args).to_dict(orient="records")
        elif tool_name == "consultar_ranking_vendas":
            result = dt.ranking_vendas(df_sales, **args).to_dict(orient="records")
        else:
            result = {"erro": f"Ferramenta desconhecida: {tool_name}"}
    except (ValueError, TypeError) as exc:
        result = {"erro": str(exc)}

    return json.dumps(result, ensure_ascii=False, default=json_default)


def _run_tool_loop(client, model, messages, df_sales, max_rounds=5):
    """ Executa o loop de ferramentas para obter a resposta do modelo limitado a max_round por questão."""
    tools_used = []

    for _ in range(max_rounds):
        response = client.chat.send(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=False,
        )

        message = response.choices[0].message
        tool_calls = getattr(message, "tool_calls", None)

        if not tool_calls:
            content = getattr(message, "content", None)
            if isinstance(content, str) and content.strip():
                return content, tools_used
            return "O modelo não retornou uma resposta válida. Tente novamente.", tools_used

        messages.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in tool_calls
                ],
            }
        )

        for tc in tool_calls:
            fn_name = tc.function.name
            raw_args = tc.function.arguments or "{}"
            try:
                fn_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except json.JSONDecodeError:
                fn_args = {}

            tool_output = execute_tool(fn_name, fn_args, df_sales)
            tools_used.append({"name": fn_name, "arguments": fn_args, "output": tool_output})

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "name": fn_name,
                    "content": tool_output,
                }
            )

    return "A consulta excedeu o limite de chamadas de ferramentas. Tente reformular a pergunta.", tools_used


def ask_openrouter(question, df_sales, history=None):
    """Envia a pergunta ao OpenRouter com Tool Calling e retorna (resposta)."""
    if not OPENROUTER_API_KEY:
        return (
            "Chave `OPENROUTER_API_KEY` não configurada no arquivo `.env`.",
            [],
        )

    models_to_try = [DEFAULT_MODEL]
    if ALTERNATIVE_MODEL and ALTERNATIVE_MODEL not in models_to_try:
        models_to_try.append(ALTERNATIVE_MODEL)

    base_messages = [{"role": "system", "content": build_system_prompt(df_sales)}]
    if history:
        for msg in history[-6:]:
            if msg.get("role") in ("user", "assistant") and msg.get("content"):
                base_messages.append({"role": msg["role"], "content": msg["content"]})
    base_messages.append({"role": "user", "content": question})

    last_error = None
    for model in models_to_try:
        try:
            with OpenRouter(api_key=OPENROUTER_API_KEY) as client:
                return _run_tool_loop(client, model, list(base_messages), df_sales)
        except Exception as exc:
            last_error = exc
            print(f"[OpenRouter] Falha no modelo {model}: {exc}")

    return (
        f"Não foi possível obter resposta do OpenRouter no momento ({last_error}). Tente novamente.",
        [],
    )
