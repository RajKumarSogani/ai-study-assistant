import streamlit as st
from pypdf import PdfReader
import ollama


# -----------------------------
# Page settings
# -----------------------------
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="centered"
)

# App title
st.title("📚 AI Study Assistant")
st.write(
    "Upload a PDF and generate summaries, quizzes, "
    "and answers using a local Ollama AI model."
)


# -----------------------------
# Read text from PDF
# -----------------------------
def extract_text_from_pdf(pdf_file):

    reader = PdfReader(pdf_file)

    extracted_text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            extracted_text += page_text + "\n"

    return extracted_text


# -----------------------------
# Ask Ollama
# -----------------------------
def ask_ai(prompt):

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


# -----------------------------
# Upload PDF
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload your study PDF",
    type=["pdf"]
)


if uploaded_file is not None:

    try:

        pdf_text = extract_text_from_pdf(
            uploaded_file
        )

        # Check whether the PDF contains text
        if not pdf_text.strip():

            st.error(
                "No readable text was found in this PDF. "
                "Try another PDF."
            )

            st.stop()

        # Store PDF text
        st.session_state["pdf_text"] = pdf_text

        st.success(
            "PDF uploaded and read successfully!"
        )

        st.write(
            f"Extracted approximately "
            f"{len(pdf_text):,} characters."
        )

        # Show extracted text
        with st.expander(
            "View extracted text"
        ):

            st.write(pdf_text)

    except Exception as error:

        st.error(
            f"Could not read the PDF: {error}"
        )

        st.stop()


# -----------------------------
# Create tabs
# -----------------------------
if "pdf_text" in st.session_state:

    pdf_text = st.session_state["pdf_text"]

    summary_tab, quiz_tab, question_tab = st.tabs(
        [
            "📝 Summary",
            "🧠 Quiz",
            "❓ Ask a Question"
        ]
    )


    # -------------------------
    # Summary tab
    # -------------------------
    with summary_tab:

        st.header("Generate a Summary")

        if st.button(
            "Generate Summary",
            key="summary_button"
        ):

            with st.spinner(
                "Generating summary..."
            ):

                prompt = f"""
You are a helpful AI study assistant.

Create a clear and easy-to-understand
summary from the PDF text below.

Use:
- Headings
- Important points
- Bullet points
- Simple explanations

PDF text:

{pdf_text[:15000]}
"""

                try:

                    summary = ask_ai(prompt)

                    st.subheader("Summary")

                    st.write(summary)

                except Exception as error:

                    st.error(
                        f"Could not generate "
                        f"the summary: {error}"
                    )


    # -------------------------
    # Quiz tab
    # -------------------------
    with quiz_tab:

        st.header("Generate a Quiz")

        number_of_questions = st.slider(
            "Number of questions",
            min_value=3,
            max_value=10,
            value=5
        )

        if st.button(
            "Generate Quiz",
            key="quiz_button"
        ):

            with st.spinner(
                "Creating quiz..."
            ):

                prompt = f"""
You are a helpful AI study assistant.

Create {number_of_questions}
multiple-choice questions based only
on the PDF text below.

For every question:

1. Write the question.
2. Give four options:
   A, B, C, and D.
3. Show the correct answer.
4. Give a short explanation.

PDF text:

{pdf_text[:15000]}
"""

                try:

                    quiz = ask_ai(prompt)

                    st.subheader("Quiz")

                    st.write(quiz)

                except Exception as error:

                    st.error(
                        f"Could not generate "
                        f"the quiz: {error}"
                    )


    # -------------------------
    # Ask question tab
    # -------------------------
    with question_tab:

        st.header("Ask About Your PDF")

        user_question = st.text_input(
            "Enter your question"
        )

        if st.button(
            "Get Answer",
            key="answer_button"
        ):

            if not user_question.strip():

                st.warning(
                    "Please enter a question first."
                )

            else:

                with st.spinner(
                    "Finding the answer..."
                ):

                    prompt = f"""
You are a helpful AI study assistant.

Answer the user's question using only
the PDF text below.

If the answer is not available in
the PDF, say:

"I could not find this information
in the PDF."

PDF text:

{pdf_text[:15000]}

User question:

{user_question}
"""

                    try:

                        answer = ask_ai(prompt)

                        st.subheader("Answer")

                        st.write(answer)

                    except Exception as error:

                        st.error(
                            f"Could not generate "
                            f"the answer: {error}"
                        )