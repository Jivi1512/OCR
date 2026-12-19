import json
import pymupdf
import pytesseract
from PIL import Image
from datetime import datetime, timezone

def extract_pdf_data(pdf_bytes, source_name):
    pages_data=[]
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
        metadata=document.metadata
        for page_number, page in enumerate(document, start=1):
            extracted_text=page.get_text("text", sort=True).strip()
            ocr_text=""
            if len(extracted_text)<40:
                pixmap=page.get_pixmap(dpi=300, alpha=False)
                image=Image.frombytes(
                    "RGB",
                    [pixmap.width, pixmap.height],
                    pixmap.samples)
                ocr_text=pytesseract.image_to_string(
                    image,
                    lang="eng",
                    config="--oem 3 --psm 3"
                ).strip()
            if len(ocr_text)>len(extracted_text):
                final_text=ocr_text
                extraction_method="OCR"
            else:
                final_text=extracted_text
                extraction_method="TEXT_EXTRACTION"
            pages_data.append({
                "page_number":page_number,
                "extraction_method":extraction_method,
                "character_count":len(final_text),
                "content":final_text})
        document_data={
            "source_file":source_name,
            "total_pages":len(document),
            "processed_at":datetime.now(timezone.utc).isoformat(),
            "metadata":metadata,
            "pages":pages_data}
    return document_data

def get_extraction_summary(data):
    total_characters=sum(
        page["character_count"] for page in data["pages"])
    ocr_pages=sum(
        page["extraction_method"]=="OCR"
        for page in data["pages"])
    text_pages=sum(
        page["extraction_method"]=="TEXT_EXTRACTION"
        for page in data["pages"])
    return {
        "total_pages":data["total_pages"],
        "total_characters":total_characters,
        "ocr_pages":ocr_pages,
        "text_pages":text_pages}
def save_json(data):
    return json.dumps(
        data,
        ensure_ascii=False,
        indent=4)
