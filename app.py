
import streamlit as st
from pdf_ocr import extract_pdf_data, get_extraction_summary, save_json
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
    st.subheader("Document Metadata")
    st.json(data["metadata"])
    st.subheader("Extracted Content")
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