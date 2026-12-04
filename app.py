import os
import streamlit as st
from dotenv import load_dotenv
from agent_engine import AgentEngine
from storage import Store
from document_store import DocumentStore

ROOT = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(ROOT, ".env"))

st.set_page_config(
    page_title="MUKESH AI STUDIO",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(circle at 12% 0%, #172b35 0, #0b1118 38%, #080d13 100%); }
[data-testid="stSidebar"] { background: #0c151d; border-right: 1px solid #223541; }
.block-container { padding-top: 1.5rem; max-width: 1440px; }
.hero { padding: 1.35rem 1.6rem; border: 1px solid #294452; border-radius: 20px;
        background: linear-gradient(115deg, rgba(20,55,65,.95), rgba(13,25,36,.94)); margin-bottom: 1.2rem; }
.hero-kicker { color: #9bd8c6; letter-spacing: .16em; font-size: .72rem; font-weight: 700; }
.hero h1 { margin: .35rem 0 .25rem 0; font-size: 2rem; color: #f4fbff; }
.hero p { color: #b6cbd2; margin: 0; }
.panel { background: rgba(17,29,39,.86); border: 1px solid #263d49; border-radius: 16px; padding: 1rem 1.15rem; }
.metric { color: #91aeb8; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; }
.metric-value { color: #f1fbff; font-size: 1.55rem; font-weight: 750; margin-top: .2rem; }
.small-muted { color: #91a7b1; font-size: .85rem; }
div[data-testid="stChatMessage"] { background: rgba(17,29,39,.72); border: 1px solid #263d49; border-radius: 14px; padding: .6rem .8rem; }
.stButton > button { border-radius: 10px; border: 1px solid #3d6974; }
.stButton > button[kind="primary"] { background: #76d7b1; color: #07120f; border: 0; font-weight: 700; }
hr { border-color: #263d49; }
</style>
""", unsafe_allow_html=True)

store = Store(os.path.join(ROOT, "data", "agent.db"))
docs = DocumentStore(os.path.join(ROOT, "data", "documents"))
key = os.getenv("NVIDIA_API_KEY", "").strip()
base = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").strip()
model = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-bolt-e4b").strip()

if "messages" not in st.session_state:
    st.session_state.messages = store.load_recent_messages()
if "trace" not in st.session_state:
    st.session_state.trace = []
if "pending_memory" not in st.session_state:
    st.session_state.pending_memory = None
if "page" not in st.session_state:
    st.session_state.page = "Chat"

with st.sidebar:
    st.markdown("## ✦ MUKESH AI")
    st.caption("PERSONAL AGENT WORKSPACE")
    st.divider()
    pages = ["Chat", "Memory", "Knowledge", "Tools", "Agent Activity", "Settings"]
    for page in pages:
        if st.button(("●  " if st.session_state.page == page else "　") + page,
                     key="nav_" + page, use_container_width=True,
                     type="primary" if st.session_state.page == page else "secondary"):
            st.session_state.page = page
            st.rerun()
    st.divider()
    st.markdown("**NVIDIA NIM CONNECTION**")
    if key:
        st.success("API key loaded securely")
    else:
        st.warning("API key not configured")
    st.caption("Credentials are read from local .env / host Secrets and never shown.")
    st.caption(f"Model: `{model}`")
    st.divider()
    st.caption("MUKESH AI STUDIO • BUILD 2.1")

def hero(title, subtitle):
    st.markdown(f"""<div class="hero"><div class="hero-kicker">MUKESH AI STUDIO / AGENT 2.1</div>
    <h1>{title}</h1><p>{subtitle}</p></div>""", unsafe_allow_html=True)

def stat(label, value):
    st.markdown(f'<div class="panel"><div class="metric">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

page = st.session_state.page

if page == "Chat":
    hero("Your AI workspace.", "Ask questions, run tools, search the web, and work with your uploaded documents.")
    c1, c2, c3 = st.columns(3)
    with c1: stat("Saved memories", len(store.get_note_rows()))
    with c2: stat("Knowledge files", len(docs.list_files()))
    with c3: stat("Agent mode", "Ready" if key else "Setup needed")
    with st.sidebar:
        st.markdown("**RUN CONFIGURATION**")
        mode = st.selectbox("Workflow", ["Single smart agent", "Team workflow"])
        critic = st.toggle("Critic quality review", True)
        approval = st.toggle("Approve memory before saving", True)
        steps = st.slider("Maximum tool steps", 1, 8, 4)
        if st.button("＋ New conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_memory = None
            st.rerun()
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    prompt = st.chat_input("Message Mukesh AI Agent…")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        store.save_message("user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            if not key:
                answer = "NVIDIA_API_KEY is missing. Add it to your local .env file and restart the app."
                st.error(answer)
            else:
                engine = AgentEngine(key, base, model, store, docs)
                # Pass only earlier turns; AgentEngine appends the current prompt itself.
                history = st.session_state.messages[:-1]
                try:
                    with st.status("Agent is working…", expanded=True) as status:
                        result = engine.run(prompt, history[-12:], steps,
                                            mode == "Team workflow", critic, approval)
                        for line in result["trace"]:
                            st.write(line)
                        status.update(label="Task completed", state="complete", expanded=False)
                    answer = result["answer"]
                    st.markdown(answer)
                    st.session_state.trace = result["trace"]
                    if result.get("pending_memory"):
                        st.session_state.pending_memory = result["pending_memory"]
                except Exception as exc:
                    answer = f"Agent error: {exc}"
                    st.error(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
            store.save_message("assistant", answer)
    if st.session_state.pending_memory:
        st.divider()
        st.warning("The agent suggested saving this memory. Review it before approval.")
        st.write(st.session_state.pending_memory)
        a, b = st.columns(2)
        with a:
            if st.button("Approve and save", type="primary"):
                store.save_note(st.session_state.pending_memory)
                st.session_state.pending_memory = None
                st.success("Memory saved.")
                st.rerun()
        with b:
            if st.button("Reject suggestion"):
                st.session_state.pending_memory = None
                st.info("Suggestion discarded.")

elif page == "Memory":
    hero("Memory center.", "Review and manage the information your agent is allowed to retain.")
    notes = store.get_note_rows()
    stat("Stored memories", len(notes))
    st.subheader("Add a memory")
    with st.form("add_memory", clear_on_submit=True):
        new_note = st.text_area("Memory", placeholder="Example: I prefer explanations in step-by-step Tanglish.")
        submitted = st.form_submit_button("Save memory", type="primary")
        if submitted:
            if new_note.strip():
                store.save_note(new_note.strip())
                st.success("Memory saved.")
                st.rerun()
            else:
                st.warning("Enter a memory first.")
    st.divider()
    st.subheader("Saved memories")
    if not notes:
        st.info("No memories saved yet.")
    for note_id, note in notes:
        with st.container(border=True):
            edited = st.text_area("Memory content", value=note, key=f"note_{note_id}", label_visibility="collapsed")
            x, y = st.columns([1, 5])
            with x:
                if st.button("Update", key=f"update_{note_id}"):
                    if edited.strip():
                        store.update_note(note_id, edited.strip())
                        st.success("Updated.")
                        st.rerun()
            with y:
                if st.button("Delete", key=f"delete_{note_id}"):
                    store.delete_note(note_id)
                    st.success("Deleted.")
                    st.rerun()

elif page == "Knowledge":
    hero("Knowledge library.", "Upload reference documents and let the agent retrieve relevant passages.")
    uploads = st.file_uploader("Add PDF, DOCX, TXT or Markdown files",
                               type=["pdf", "docx", "txt", "md"], accept_multiple_files=True)
    if uploads:
        added = sum(bool(docs.add_file(f.name, f.getvalue())) for f in uploads)
        if added:
            st.success(f"Added {added} document(s).")
    files = docs.list_files()
    st.subheader(f"Indexed documents · {len(files)}")
    if files:
        for filename in files:
            st.markdown(f"- 📄 {filename}")
    else:
        st.info("Your knowledge library is empty. Upload a document to get started.")
    st.caption("Current retrieval is local keyword matching, not vector-based RAG.")

elif page == "Tools":
    hero("Toolbox.", "Small utilities the agent can call while solving a task.")
    from tools import calculator, current_datetime, web_search
    tab1, tab2, tab3 = st.tabs(["Calculator", "Date & time", "Web search"])
    with tab1:
        expr = st.text_input("Arithmetic expression", placeholder="(125 * 4) / 5")
        if st.button("Calculate", key="calc_btn"):
            st.code(calculator(expr))
    with tab2:
        st.write("Current local system time")
        st.code(current_datetime())
    with tab3:
        q = st.text_input("Search query")
        if st.button("Search web", key="web_btn") and q.strip():
            with st.spinner("Searching…"):
                st.write(web_search(q))

elif page == "Agent Activity":
    hero("Agent activity.", "Inspect the latest visible planner, executor, critic and coordinator trace.")
    if st.session_state.trace:
        for i, item in enumerate(st.session_state.trace, 1):
            st.markdown(f"**{i:02d}**  {item}")
    else:
        st.info("No agent run recorded in this session yet. Start a chat task to see activity.")
    st.divider()
    st.subheader("Conversation export")
    export_text = "\n\n".join(f'{m["role"].upper()}: {m["content"]}' for m in st.session_state.messages)
    st.download_button("Download conversation (.txt)", export_text, "mukesh_agent_chat.txt")

else:
    hero("Settings & security.", "Connection configuration and project capabilities.")
    st.subheader("NVIDIA NIM")
    st.write("Connection status:", "Connected configuration found" if key else "Missing API key")
    st.write("Base URL:", base)
    st.write("Model:", model)
    st.info("Keep your NVIDIA key only in the local .env file or deployment Secrets. Never paste it into chat or commit it to GitHub.")
    st.subheader("Current capabilities")
    for item in ["Bounded agent loop", "SQLite conversation history", "Editable persistent memory", "Calculator, date/time and web search",
                 "PDF / DOCX / TXT / Markdown knowledge uploads", "Human approval for memory", "Optional Critic review", "Lightweight team workflow"]:
        st.markdown(f"- ✓ {item}")
    st.caption("Limitations: keyword-based document retrieval; lightweight single-process team workflow; no image/audio/video perception in this build.")
