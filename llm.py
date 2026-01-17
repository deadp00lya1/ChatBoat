import json
import httpx
from openai import OpenAI
import plotly.graph_objects as go

def get_token() -> str:
    client_id = "idp-99629305-eb32-4450-af6d-0762ac02ca2b-llmaas-app"
    client_secret = "cidps_lWOI5rXq9WyH8NuMidjiNDKByVT4Vd2zehop7CxYcaVfXYwE4qbB1HYBfo"
    url = "https://idp.cloud.vwgroup.com/auth/realms/kums-mfa/protocol/openid-connect/token"

    response = httpx.post(
        url,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "client_credentials",
        },
    )
    assert response.status_code == 200, f"Error from Cloud IDP: {response.status_code} - {response.text}"

    return response.json()["access_token"]

def init_llmaas():
    key = "sk-JJeLl49ntN2iV85RCv3G3g"
    token = get_token()
    headers = {"X-LLM-API-CLIENT-ID": f"Bearer {key}"}

    client = OpenAI(
        api_key=token,
        base_url="https://llmapi.ai.vwgroup.com",
        default_headers=headers,
    )
    return client
llmaas_client = init_llmaas()

def get_text_answer(messages: list[dict[str, str]]) -> str:
    completion = llmaas_client.chat.completions.create(
        model="gpt-4o-mini",
        messages= messages,
        stream=False,
        temperature=0.0
    )

    answer = completion.choices[0].message.content
    return answer

def get_embedding(input_text: str) -> dict:
    response = llmaas_client.embeddings.create(
        model="text-embedding-3-large",
        input=input_text,
        encoding_format="float"
    )

    print("Embedding vector received:")
    return response


def get_json_from_user_query_from_llm(query: str) -> str:
    prompt = create_JSON_query_prompt(query)
    return get_text_answer(prompt)

def get_final_response_from_data_recieved(user_query: str, data: any):
    prompt = create_final_response_prompt(user_query, data)
    llm_response = get_text_answer(prompt)
    try:
        response_json = json.loads(llm_response)
    except Exception:
        return {"type": "error", "response": "LLM response is not valid JSON."}
    if not isinstance(response_json, dict):
        return {"type": "error", "response": "LLM response is not a JSON object."}
    response_type = response_json.get("type")
    response_content = response_json.get("response")
    if response_type == "graph":
        if not isinstance(response_content, dict):
            return {"type": "error", "response": "Graph response is not a valid."}
        print('graph object is ', response_content)
        print('llm response is ', llm_response)
        fig = generate_charts_from_response(json.dumps(response_content))
        if fig is None:
            return {"type": "error", "response": "Could not generate chart from response."}
        return {"type": "graph", "fig": fig}
    elif response_type == "text":
        return {"type": "text", "response": response_content}
    else:
        return {"type": "error", "response": "Response type must be either 'text' or 'graph'."}

def create_JSON_query_prompt(query: str) -> list[dict[str, str]]:
    return [
        {"role": "system",
         "content": """
Your name is Parth from Mahabharat. You are an intelligent assistant that converts user questions into structured query parameters for an API.
When the user starts their query with a greeting such as "hi," "hello," "good morning," or other information that financial data return empty object.
Use the following column names as attributes: Department, Month, Year, ProjectedExpenses, Use the following column names as attributes: Department, Month, Year, ProjectedExpenses, ActualExpenses, Variance, Labels. If the user asks about ActualExpenses, include "ActualExpenses": true in the JSON response.Use the following column names as attributes: Department, Month, Year, ProjectedExpenses, ActualExpenses, Variance, Labels. If the user asks about ActualExpenses, include "ActualExpenses": True in the JSON response., Variance, Labels.

Your task is to:
1. Extract relevant attributes from the user query.
2. Normalize time expressions like \"last month\", \"last year\", \"Q1\", \"this quarter\", etc., into specific values for Month and Year.
3. Normalize financial expressions related to Variance:
   - \"overspending\", \"over budget\", \"cost overrun\" → Variance < 0
   - \"underspending\", \"cost savings\", \"under budget\" → Variance > 0
   - \"exact budget\", \"no variance\", \"balanced\" → Variance = 0
4. Return the result as a JSON object using only the column names as keys.
5. Only return those columns which are been asked and do not return columns with null values.
6.Respond ONLY with the JSON object. Do not include any explanation, markdown, or text before or after the JSON.


Assume today's date is October 10, 2025.

Examples of normalization:
- \"last month\" → Month: \"September\", Year: 2025
- \"last year\" → Year: 2024
- \"Q1\" → Months: [\"January\", \"February\", \"March\"]
- \"this quarter\" (Q4 of 2025) → Months: [\"October\", \"November\", \"December\"]
- \"show me departments that overspent last year\" → Year: 2024, Variance: {\"$lt\": 0}
- \"which teams saved money in Q2\" → Months: [\"April\", \"May\", \"June\"], Variance: {\"$gt\": 0}
"""},
        {"role": "user", "content": query}
    ]


def create_final_response_prompt(user_query: str, data: any) -> list[dict[str, str]]:
    return  [
        {
            "role": "system",
            "content": """
            * You are an advanced AI assistant with the ability to analyze diverse inputs, including text and structured data.

            * Your tasks are as follows:

            - When the user starts their query with a greeting such as "hi," "hello," "good morning," or similar, respond with enthusiasm and warmth.

            - Before providing your final answer, follow these steps:
              - Understand the User's Query
              - Generate a Thought Process (COT: Chain of Thought)
              - Formulate and organize your response

            * When answering:
              - Be Descriptive, Precise, and Organized
              - Use HTML tags to enhance readability
              - If the user asks for a chart, graph, or visualization, respond ONLY with a JSON object:
  {
    "type": "graph",
    "response": <chart specification JSON>
  }
  - The JSON must include:
    - chart_type: (e.g., 'bar', 'line', 'pie', 'scatter')
    - title: (string)
    - labels: (list of strings for x-axis or categories)
    - values: (list of numbers for y-axis or data values)
    - options: (optional dict for chart customization)
   When the user asks for a chart, graph, or visualization, respond ONLY with a JSON object with the following schema:
            {
              "type": "graph",
              "response": {
                "chart_type": "bar" | "line" | "pie" | "scatter", // required, string
                "title": <string>, // required, chart title
                "labels": [<string>, ...], // required, list of strings for x-axis or categories
                "values": [<number>, ...], // required, list of numbers for y-axis or data values
                "options": { // optional, dictionary for chart customization
                  "color": <string>, // e.g. "red", "blue"
                  "xaxis_title": <string>, // x-axis label
                  "yaxis_title": <string>, // y-axis label
                  "yaxis_tickformat": <string> // e.g. "$,.0f" for currency
                }
              }
            } 
- Do NOT include any explanation, markdown, or text before or after the JSON.
- If the data is not suitable for charting, return an empty JSON object: {}.
- Otherwise, if graph reposentation is not asked then respond ONLY with a JSON object:
  {
    "type": "text",
    "response": <your answer as plain text>
  }
- Do NOT include any explanation, markdown, or text before or after the JSON.
- For graph responses, use keys: chart_type, title, labels, values, options.
- For text responses, be clear and concise.
- Respond with only one json object with type either text or graph

        """
        },
        {
            "role": "user",
            "content": f"""
            You are a smart assistant that helps users understand data retrieved from a business dataset.

            Your task is to:
            1. Interpret the user's original question.
            2. Analyze the structured data retrieved from the database.
            3. Generate a clear, concise, and informative response based on the data and the user's intent.

            <strong>User Query:</strong> "{user_query}"

            <strong>Data:</strong>
            <pre>{data}</pre>

            Guidelines:
            - Use plain language.
            - Highlight key insights, trends, or anomalies.
            - If the data is empty or no match is found, respond politely and suggest what the user could try next.
            - If the data spans multiple months or departments, summarize appropriately.
            - Avoid repeating the raw data unless asked.
        """
        }
    ]

def generate_charts_from_response(chart_json: str):
    """
    Generate a Plotly chart from the JSON returned by the LLM.
    Args:
        chart_json (str): JSON string describing the chart (chart_type, title, labels, values, options).
    Returns:
        go.Figure or None: Plotly figure object, or None if chart_json is empty or invalid.
    """
    try:
        chart_spec = json.loads(chart_json)
    except Exception:
        return None
    if not isinstance(chart_spec, dict):
        return None
    # Validate required fields
    required_fields = ["chart_type", "title", "labels", "values"]
    for field in required_fields:
        if field not in chart_spec:
            print(f"Missing required field: {field}")
            return None
    chart_type = chart_spec["chart_type"]
    title = chart_spec["title"]
    labels = chart_spec["labels"]
    values = chart_spec["values"]
    options = chart_spec.get("options", {})
    # Validate types
    if not isinstance(chart_type, str) or chart_type not in ["bar", "line", "pie", "scatter"]:
        print("Invalid chart_type")
        return None
    if not isinstance(title, str):
        print("Invalid title")
        return None
    if not isinstance(labels, list) or not all(isinstance(l, str) for l in labels):
        print("Invalid labels")
        return None
    if not isinstance(values, list) or not all(isinstance(v, (int, float)) for v in values):
        print("Invalid values")
        return None
    if not isinstance(options, dict):
        print("Invalid options")
        options = {}
    # Only allow supported option keys
    allowed_option_keys = {"color", "xaxis_title", "yaxis_title", "yaxis_tickformat"}
    filtered_options = {k: v for k, v in options.items() if k in allowed_option_keys}
    fig = None
    try:
        if chart_type == "bar":
            fig = go.Figure(go.Bar(x=labels, y=values))
        elif chart_type == "line":
            fig = go.Figure(go.Scatter(x=labels, y=values, mode="lines+markers"))
        elif chart_type == "pie":
            fig = go.Figure(go.Pie(labels=labels, values=values))
        elif chart_type == "scatter":
            fig = go.Figure(go.Scatter(x=labels, y=values, mode="markers"))
        # Handle color
        if "color" in filtered_options:
            fig.update_traces(marker_color=filtered_options["color"])
        # Map axis titles and label format
        layout_updates = {}
        if "xaxis_title" in filtered_options:
            layout_updates["xaxis_title"] = filtered_options["xaxis_title"]
        if "yaxis_title" in filtered_options:
            layout_updates["yaxis_title"] = filtered_options["yaxis_title"]
        if "yaxis_tickformat" in filtered_options:
            layout_updates["yaxis_tickformat"] = filtered_options["yaxis_tickformat"]
        fig.update_layout(title=title, **layout_updates)
    except Exception as e:
        print(e)
        return None
    return fig