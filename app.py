import streamlit as st
from llm import summarize_document, answer_question
from main import extract_pdf_data, get_extraction_summary, save_json
st.set_page_config(
    page_title="PDF OCR Extractor",
    layout="wide"
)
st.title("PDF Document OCR Extractor")
st.write("Upload a PDF to extract and structure its text content.")
uploaded_file=st.file_uploader(
    "Upload PDF Document",
    type=["pdf"],
    accept_multiple_files=False)
if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")
    if st.button("Extract Text", type="primary"):
        try:
            with st.spinner("Processing PDF and extracting text..."):
                pdf_bytes=uploaded_file.getvalue()
                extracted_data=extract_pdf_data(
                    pdf_bytes,
                    uploaded_file.name)
                summary=get_extraction_summary(extracted_data)
                json_data=save_json(extracted_data)
                st.session_state["extracted_data"]=extracted_data
                st.session_state["json_data"]=json_data
                st.session_state["summary"]=summary
        except Exception as error:
            st.error(f"Processing failed: {error}")
if "extracted_data" in st.session_state:
    data=st.session_state["extracted_data"]
    summary=st.session_state["summary"]
    st.divider()
    st.subheader("Extraction Summary")
    col1,col2,col3,col4=st.columns(4)
    col1.metric("Total Pages",summary["total_pages"])
    col2.metric("Characters",summary["total_characters"])
    col3.metric("OCR Pages",summary["ocr_pages"])
    col4.metric("Text Extraction Pages",summary["text_pages"])
    st.divider()
    for page in data["pages"]:
        with st.expander(
            f"Page {page['page_number']} | {page['extraction_method']} | {page['character_count']} characters"):
            st.text_area(
                f"Page {page['page_number']} Content",
                value=page["content"],
                height=300,
                disabled=True,
                key=f"page_{page['page_number']}")
    st.divider()
    st.subheader("Download Extracted Data")
    st.download_button(
        label="Download JSON",
        data=st.session_state["json_data"],
        file_name=f"{data['source_file'].rsplit('.',1)[0]}_extracted.json",
        mime="application/json")
if "extracted_data" in st.session_state:

    st.divider()
    st.header("AI Document Assistant")

    api_key=st.secrets["459b0a57574c4593b70a2d8f66334bc7.4q2LYlwOLolC7_ajLDvrPa88"]
    model=st.secrets.get("OLLAMA_MODEL","gemma4:31b")

    tab1,tab2=st.tabs([
        "Document Summarisation",
        "Ask Questions"
    ])

    with tab1:

        st.subheader("Generate Document Summary")

        if st.button("Summarise Document"):

            try:

                with st.spinner("Generating summary using Ollama..."):

                    summary=summarize_document(
                        st.session_state["extracted_data"],
                        api_key,
                        model
                    )

                    st.session_state["ai_summary"]=summary

            except Exception as error:
                st.error(f"Summarisation failed: {error}")

        if "ai_summary" in st.session_state:

            st.markdown(st.session_state["ai_summary"])

            st.download_button(
                "Download Summary",
                data=st.session_state["ai_summary"],
                file_name="document_summary.txt",
                mime="text/plain"
            )

    with tab2:

        st.subheader("Ask Questions About Your Document")

        question=st.text_input(
            "Enter your question",
            placeholder="What are the main findings of this document?"
        )

        if st.button("Get Answer"):

            if not question.strip():
                st.warning("Please enter a question.")

            else:

                try:

                    with st.spinner("Searching document and generating answer..."):

                        answer=answer_question(
                            st.session_state["extracted_data"],
                            question,
                            api_key,
                            model
                        )

                        st.session_state["ai_answer"]=answer

                except Exception as error:
                    st.error(f"Question answering failed: {error}")

        if "ai_answer" in st.session_state:

            st.markdown("### Answer")
            st.write(st.session_state["ai_answer"])
