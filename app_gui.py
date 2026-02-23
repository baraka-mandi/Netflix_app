import streamlit as st
import requests
import pandas as pd
from llm_utils import generate_graphql_from_text

# Configuration
FLASK_URL = "http://localhost:5001/graphql"

st.set_page_config(layout="wide", page_title="Netflix DB Manager", page_icon="🎬")

def local_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass # Ignored if running without the CSS file

local_css("style.css")

col1, col2 = st.columns([1, 12])
with col1: st.markdown("## 🎬") 
with col2: st.title("NETFLIX DATABASE MANAGER")

st.markdown("---")
st.subheader("🤖 Ask the AI")
user_query = st.text_input("", placeholder="Ex: 'List 5 US comedy movies' or 'Update Taxi Driver runtime to 120'")

if st.button("🚀 Execute Command"):
    if not user_query:
        st.warning("⚠️ Please enter a query first.")
    else:
        status_placeholder = st.empty()
        with status_placeholder.status("🧠 Consulting Llama 3.2...", expanded=True) as status:
            try:
                generated_gql = generate_graphql_from_text(user_query)
                status.update(label="GraphQL Generated!", state="complete", expanded=False)
            except Exception as e:
                status.update(label="AI Failed", state="error")
                st.error(f"AI Connection Error: {e}")
                st.stop()

        with st.expander("Show Generated GraphQL Query", expanded=False):
            st.code(generated_gql, language="graphql")

        try:
            response = requests.post(FLASK_URL, json={'query': generated_gql})
            
            if response.status_code == 200:
                result_json = response.json()
                
                if "errors" in result_json:
                    st.error("❌ GraphQL Error")
                    st.json(result_json["errors"])
                else:
                    data_wrapper = result_json.get("data", {})
                    if not data_wrapper:
                        st.info("Query executed successfully, but returned no data.")
                        st.json(result_json)
                    else:
                        action_key = list(data_wrapper.keys())[0]
                        payload = data_wrapper[action_key]

                        st.markdown(f"### 📊 Result: {action_key}")
                        
                        # Handle Query Results (Lists)
                        if isinstance(payload, list):
                            if len(payload) > 0:
                                df = pd.DataFrame(payload)
                                st.dataframe(df, use_container_width=True, hide_index=True)
                                st.success(f"✅ Found {len(payload)} entries. Limited to 100 results")
                            else:
                                st.warning("⚠️ No entries found matching your criteria.")
                        
                        # Handle Mutation Results (Dict containing success/message)
                        elif isinstance(payload, dict) and "success" in payload:
                            if payload["success"]:
                                st.success(f"✅ {payload.get('message', 'Action Completed Successfully!')}")
                            else:
                                st.error(f"❌ {payload.get('message', 'Action Failed.')}")
                                
                            # If a movie object was returned in the payload, render it
                            if payload.get("movie"):
                                df = pd.DataFrame([payload["movie"]])
                                st.dataframe(df, use_container_width=True, hide_index=True)
                        
                        # Fallback for standard dict queries
                        elif isinstance(payload, dict):
                            st.success("✅ Operation Successful")
                            df = pd.DataFrame([payload])
                            st.dataframe(df, use_container_width=True, hide_index=True)
                        
            else:
                st.error(f"❌ Server Error: {response.status_code}")
                with st.expander("See Error Details"):
                    st.code(response.text)

        except requests.exceptions.ConnectionError:
            st.error("🚫 Connection Refused. Please ensure 'python app.py' is running on Port 5001.")