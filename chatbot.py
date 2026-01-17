import csv
import streamlit as st
import json
from export_utils import generate_csv_report  # Import the new export utility
import uuid

# Import LLM and data filter logic
from llm import get_json_from_user_query_from_llm, get_final_response_from_data_recieved
from data_filter import filter_budget_data, load_data


#export utility
def generate_and_download_report(data, file_name="report.csv", key=None):
    """
    Generate a CSV report from data and provide a Streamlit download button.
    """
    try:
        csv_bytes, file_name = generate_csv_report(data, file_name)
        st.download_button(
            label="Download Report as CSV",
            data=csv_bytes,
            file_name=file_name,
            mime="text/csv",
            key=key
        )
    except Exception as e:
        st.error(f"Failed to generate report: {e}")


def render_welcome(user_info):
    st.markdown(
        f"<h2 style='font-weight:bold;'>Financial Insight Assistance</h2> Welcome, {user_info['full_name']} ({user_info['email']})<br><br>",
        unsafe_allow_html=True
    )


def render_predefined_questions(predefined_questions):
    st.markdown("**💬 Quick Questions:**")
    cols = st.columns(len(predefined_questions))
    for i, question in enumerate(predefined_questions):
        if cols[i].button(question, key=f"predef_{i}"):
            st.session_state["chat_input_prefill"] = question


def render_chat_history(messages):
    for idx, msg in enumerate(messages):
        with st.chat_message(msg["role"]):
            render_content(msg["content"], st, msg_index=idx)


def handle_chat_input():
    if "chat_input_prefill" in st.session_state:
        return st.chat_input("Ask me anything...", key="chat_input_prefill")
    else:
        return st.chat_input("Ask me anything...")


def process_prompt_and_create_message(prompt, user_info):
    try:
        query_json = get_json_from_user_query_from_llm(prompt)
        if isinstance(query_json, str):
            query_json = json.loads(query_json)
        if not query_json or not isinstance(query_json, dict):
            api_reply = "I'm here to assist with financial data queries. Could you please provide more specific details?"
            table_md = None
        else:
            required_filter_columns = ["Department", "Year"]
            missing_required_filters = []
            for col in required_filter_columns:
                val = query_json.get(col, None)
                if val is None or val == "" or (isinstance(val, list) and not val):
                    missing_required_filters.append(col)
            if missing_required_filters:
                api_reply = f"You have not mentioned the required field to extract: {', '.join(missing_required_filters)}"
                table_md = None
            elif "Department" in query_json and query_json.get("Department", "").strip() != user_info["Department"].strip():
                api_reply = "Sorry, you can only access data from your own department."
                table_md = None
            else:
                response = filter_budget_data(query_json)
                if response is None:
                    api_reply = {'type': 'text', 'response': "No data found for your query."}
                    table_md = None
                elif isinstance(response, dict) and "error" in response:
                    api_reply = f"Error: {response['error']}"
                    table_md = None
                else:
                    if hasattr(response, 'to_dict'):
                        json_response = response.to_dict(orient='records')
                    else:
                        json_response = response
                    download_data_response = {
                        "data": response,
                        "file_name": "report.csv"
                    }
                    api_reply = get_final_response_from_data_recieved(prompt, json_response)
                    if api_reply is not None and 'type' in api_reply and api_reply['type'] == 'text':
                        api_reply['download_data'] = download_data_response
                    import pandas as pd
                    if hasattr(response, 'head'):
                        table_md = response.head(5).to_markdown(index=False)
                    elif isinstance(response, list) and len(response) > 0 and isinstance(response[0], dict):
                        table_md = pd.DataFrame(response[:5]).to_markdown(index=False)
                    else:
                        table_md = None
    except Exception as e:
        api_reply = f"API call failed: {e}"
        table_md = None
    if table_md and isinstance(api_reply, dict) and 'response' in api_reply and api_reply['response'] is not None:
        api_reply['response'] = f"{api_reply['response']}\n\n**Top 5 records:**\n\n{table_md}"
    return {"role": "assistant", "content": api_reply}


def chat_ui(user_info):
    load_data()
    render_welcome(user_info)
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    predefined_questions = [
        "Give me data where variance is overspend for IT department for year 2023?",
        "Give me actual expense of IT department for last quarter of year 2014?"
    ]
    render_predefined_questions(predefined_questions)
    render_chat_history(st.session_state["messages"])
    prompt = handle_chat_input()
    if prompt:
        if "chat_input_prefill" in st.session_state:
            del st.session_state["chat_input_prefill"]
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.spinner("Generating response and analyzing query..."):
            assistant_msg = process_prompt_and_create_message(prompt, user_info)
        st.session_state["messages"].append(assistant_msg)
        with st.chat_message("assistant"):
            render_content(assistant_msg["content"], st, msg_index=len(st.session_state["messages"])-1)

def render_content(api_reply, st, msg_index=None):
    if api_reply is not None:
        if isinstance(api_reply, dict):
            if api_reply.get("type") in ["text", "error"]:
                st.markdown(api_reply.get("response", ""), unsafe_allow_html=True)
            elif api_reply.get("type") == "graph":
                fig = api_reply.get("fig")
                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.markdown("No chart can be generated.", unsafe_allow_html=True)
            else:
                st.markdown("Unknown response type.", unsafe_allow_html=True)
        else:
            st.markdown(str(api_reply), unsafe_allow_html=True)
        if 'download_data' in api_reply and api_reply['type'] == 'text':
            download_data = api_reply['download_data']
            # Use msg_index if provided, else generate a random key
            key = f"download_report_immediate_{msg_index}" if msg_index is not None else f"download_report_immediate_{uuid.uuid4()}"
            generate_and_download_report(download_data["data"], download_data["file_name"], key=key)
