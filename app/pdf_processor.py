import pymupdf

def extract_text_from_pdf(file_bytes: bytes) -> str:

    document = pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    )

    extracted_text = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text()

        extracted_text.append(
            f"--- Page {page_number} ---\n{text}"
        )

    document.close()

    return "\n".join(extracted_text)