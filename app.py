
import streamlit as st
from ai_engine import ask_ai
from pypdf import PdfReader
from docx import Document
from io import BytesIO

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Business Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------- BACKGROUND DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background:
    linear-gradient(rgba(10, 15, 30, 0.88), rgba(10, 15, 30, 0.94)),
    url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1920&q=80");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.main .block-container {
    max-width: 950px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

h1, h2, h3, p, label {
    color: white !important;
}

.stTextArea textarea {
    background-color: rgba(255,255,255,0.95);
    color: #111827;
    border-radius: 12px;
}

.stFileUploader {
    background-color: rgba(255,255,255,0.08);
    border: 1px dashed #8b9bb4;
    border-radius: 12px;
    padding: 15px;
}

.stButton > button {
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
}

.response-box {
    background-color: rgba(255,255,255,0.10);
    padding: 25px;
    border-radius: 15px;
    border: 1px solid rgba(255,255,255,0.2);
}

</style>
""", unsafe_allow_html=True)


# ---------------- FILE EXTRACTION ----------------

def extract_file_text(uploaded_file):

    file_name = uploaded_file.name.lower()

    if file_name.endswith((".txt", ".md", ".csv")):
        return uploaded_file.getvalue().decode(
            "utf-8", errors="replace"
        )

    elif file_name.endswith(".pdf"):
        pdf = PdfReader(BytesIO(uploaded_file.getvalue()))

        return "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        )

    elif file_name.endswith(".docx"):
        doc = Document(BytesIO(uploaded_file.getvalue()))

        return "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
        )

    else:
        raise ValueError("Unsupported file format.")


# ---------------- HEADER ----------------

st.title("🤖 AI Business Assistant")

st.markdown(
    "### Your AI-powered business growth partner"
)

st.caption(
    "Ask questions, analyse business documents, "
    "and get intelligent recommendations."
)

st.divider()


# ---------------- QUESTION INPUT ----------------

st.subheader("💡 Ask your business question")

question = st.text_area(
    "What would you like help with?",
    placeholder=(
        "Example: Analyse my business performance "
        "and suggest strategies to increase revenue..."
    ),
    height=150
)


# ---------------- FILE UPLOAD ----------------

st.subheader("📎 Attach your business document")

uploaded_file = st.file_uploader(
    "Upload a document (optional)",
    type=["pdf", "docx", "txt", "md", "csv"],
    help="Supported formats: PDF, Word, TXT, Markdown and CSV."
)

if uploaded_file:
    st.success(f"Attached: {uploaded_file.name}")


# ---------------- GENERATE ANSWER ----------------

if st.button(
    "🚀 Generate Answer",
    type="primary",
    use_container_width=True
):

    if not question.strip():

        st.warning("Please enter a business question first.")

    else:

        try:

            # Prepare the AI prompt
            final_prompt = question

            # Extract attachment content
            if uploaded_file:

                with st.spinner("Reading your attachment..."):

                    attachment_text = extract_file_text(
                        uploaded_file
                    )

                if not attachment_text.strip():
                    st.warning(
                        "No readable text was found in the attachment."
                    )
                    st.stop()

                # Limit document content to avoid excessively large prompts
                attachment_text = attachment_text[:30000]

                final_prompt = f"""
                BUSINESS QUESTION:
                {question}

                ATTACHED DOCUMENT:
                {uploaded_file.name}

                DOCUMENT CONTENT:
                {attachment_text}

                Please analyse the attached document and
                answer the business question using its contents.
                """

            # Generate response
            with st.spinner("🤖 AI is analysing your request..."):

                answer = ask_ai(final_prompt)

            st.divider()

            st.subheader("✨ AI Generated Response")

            with st.container(border=True):
                st.markdown(answer)

        except Exception as e:

            st.error(f"Something went wrong: {e}")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Powered by OpenAI | AI Business Assistant"
)
