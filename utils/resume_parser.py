import pdfplumber
import docx

def extract_text(file):

    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        text = ""
        try:
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except:
            return ""
        return text

    elif filename.endswith(".docx"):
        try:
            document = docx.Document(file)
            return "\n".join([para.text for para in document.paragraphs])
        except:
            return ""

    elif filename.endswith(".txt"):
        try:
            return file.read().decode("utf-8", errors="ignore")
        except:
            return ""

    elif filename.endswith(".doc"):
        return ""

    return ""