from pypdf import PdfReader


def extract_resume_text(pdf_path):

    # Read the PDF file
    reader = PdfReader(pdf_path)

    resume_text = ""

    # Extract text from every page
    for page in reader.pages:
        text = page.extract_text()

        if text:
            resume_text += text + "\n"

    return resume_text


if __name__ == "__main__":

    file_path = "data/resume.pdf"

    text = extract_resume_text(file_path)

    print("\n========== RESUME CONTENT ==========\n")
    print(text)

    print("\n========== EXTRACTION SUMMARY ==========")
    print("Total characters:", len(text))