import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="Customer Support Bot - Production Ready", layout="wide")

# Custom CSS for better UI
st.markdown("""
<style>
    .citation-box {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .answer-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
    }
    .debug-box {
        background-color: #fff3cd;
        padding: 10px;
        border-radius: 5px;
        font-size: 0.9em;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Customer Support Bot - Production Ready")
st.markdown("Upload documents and ask questions with **high precision** and **strict source adherence**.")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    high_precision = st.checkbox("High Precision Mode", value=True, 
                                  help="Use exact wording from documents")
    include_debug = st.checkbox("Show Debug Info", value=False,
                                help="Display retrieved chunks and similarity scores")
    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    This system uses:
    - Structure-aware parsing
    - Intelligent chunking
    - Similarity threshold filtering
    - Strict answer generation
    """)

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 Upload Documents")
    st.markdown("Supported formats: **PDF**, **DOCX**, **TXT**, **XLSX**")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "txt", "xlsx", "xls"],
        help="Upload your support documents, FAQs, or knowledge base"
    )

    if uploaded_file is not None:
        st.info(f"Selected: **{uploaded_file.name}** ({uploaded_file.size} bytes)")
        
        if st.button("📥 Upload & Index", type="primary"):
            with st.spinner("Processing document with structure preservation..."):
                files = {
                    "file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                }

                try:
                    response = requests.post(f"{API_BASE}/ingest", files=files, timeout=60)

                    if response.ok:
                        data = response.json()
                        st.success(f"✅ {data['message']}")
                        
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Chunks Indexed", data['chunks_indexed'])
                        with col_b:
                            st.metric("File Type", data.get('file_type', 'N/A'))
                    else:
                        st.error(f"❌ Error: {response.text}")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")

with col2:
    st.subheader("🔄 Manage Knowledge Base")
    
    if st.button("🗑️ Reset Vector Store", help="Delete all indexed documents"):
        with st.spinner("Resetting..."):
            try:
                response = requests.post(f"{API_BASE}/reset", timeout=10)
                if response.ok:
                    st.warning("⚠️ " + response.json()["message"])
                else:
                    st.error(f"❌ Error: {response.text}")
            except Exception as e:
                st.error(f"❌ Connection error: {str(e)}")

st.markdown("---")

# Question & Answer Section
st.subheader("💬 Ask Questions")

question = st.text_input(
    "Enter your question",
    placeholder="e.g., What is your return policy?",
    help="Ask questions about your uploaded documents"
)

if st.button("🔍 Ask", type="primary") or (question and st.session_state.get('last_question') != question):
    if question:
        st.session_state['last_question'] = question
        
        with st.spinner("Searching for answer with high precision..."):
            try:
                response = requests.post(
                    f"{API_BASE}/ask",
                    json={
                        "question": question,
                        "high_precision_mode": high_precision,
                        "include_debug": include_debug
                    },
                    timeout=30
                )

                if response.ok:
                    data = response.json()

                    # Display Answer
                    st.markdown("### 📝 Answer")
                    
                    # Format answer with better styling
                    answer_text = data["answer"].replace('\n', '<br>')
                    st.markdown(f'''
                    <div class="answer-box" style="
                        background-color: #ffffff;
                        padding: 20px;
                        border-radius: 10px;
                        border-left: 5px solid #1f77b4;
                        font-size: 16px;
                        line-height: 1.8;
                        color: #2c3e50;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    ">
                        {answer_text}
                    </div>
                    ''', unsafe_allow_html=True)

                    # Display Citations
                    st.markdown("### 📚 Sources & Citations")
                    
                    if data["citations"]:
                        for i, citation in enumerate(data["citations"], 1):
                            with st.expander(f"📄 Source {i}: {citation['source']}", expanded=(i==1)):
                                cols = st.columns(3)
                                
                                with cols[0]:
                                    if "page" in citation:
                                        page_info = citation.get("page_range", f"Page {citation['page']}")
                                        st.markdown(f"**Location:** {page_info}")
                                    else:
                                        st.markdown(f"**Chunk:** {citation['chunk_id']}")
                                
                                with cols[1]:
                                    if "section" in citation:
                                        st.markdown(f"**Section:** {citation['section']}")
                                
                                with cols[2]:
                                    st.markdown(f"**Similarity:** {citation['similarity_score']:.2%}")
                                
                                if "file_type" in citation:
                                    st.caption(f"File type: {citation['file_type']}")
                    else:
                        st.info("No sources found for this question.")

                    # Debug Information
                    if include_debug and "debug" in data:
                        st.markdown("### 🔍 Debug Information")
                        
                        debug = data["debug"]
                        
                        st.markdown(f"**Chunks Retrieved:** {debug['num_chunks_retrieved']}")
                        st.markdown(f"**Similarity Scores:** {debug['similarity_scores']}")
                        
                        st.markdown("**Retrieved Chunks:**")
                        for idx, chunk_info in enumerate(debug['retrieved_chunks'], 1):
                            with st.expander(f"Chunk {idx} - {chunk_info['metadata'].get('source', 'Unknown')}"):
                                st.text(chunk_info['text'])
                                st.json(chunk_info['metadata'])
                else:
                    st.error(f"❌ Error: {response.text}")
            except Exception as e:
                st.error(f"❌ Connection error: {str(e)}")
    else:
        st.warning("⚠️ Please enter a question.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.9em;'>
    <p>High-Precision RAG System | Structure-Aware Parsing | Strict Source Adherence</p>
</div>
""", unsafe_allow_html=True)
