import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Financial Report Analyzer", page_icon="📊")
st.title("📊 Financial Report Analyzer")
st.write("Enter a company name to analyze their latest 10-K filing.")

company_name = st.text_input("Company Name", placeholder="e.g. Apple, Tesla, Microsoft")

if st.button("Load Company"):
    if not company_name:
        st.warning("Please enter a company name.")
    else:
        with st.spinner("Fetching and processing 10-K filing..."):
            response = requests.post(f"{API_URL}/load", json={"company_name": company_name})
            data = response.json()
            if "error" in data:
                st.error(data["error"])
            else:
                st.session_state.collection_name = data["collection_name"]
                st.session_state.entity_name = data["entity_name"]
                st.session_state.ticker = data["ticker"]
                st.success(f"Loaded: {data['entity_name']} ({data['ticker']})")

if "collection_name" in st.session_state:
    st.markdown("---")
    st.subheader(f"Chat with {st.session_state.entity_name}'s 10-K Filing")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    question = st.chat_input("Ask a question about the filing...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = requests.post(f"{API_URL}/ask", json={
                    "collection_name": st.session_state.collection_name,
                    "question": question
                })
                answer = response.json()["answer"]
                st.write(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})