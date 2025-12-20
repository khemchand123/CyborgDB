from pypdf import PdfReader

pdf_path = "/home/khem-chand/Hackathon/cyborg/cyborg-server-client/docs/output.pdf"

reader = PdfReader(pdf_path)

print("----- PDF Content Start -----")

for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text()
    print(f"\n--- Page {page_number} ---")
    print(text)

print("\n----- PDF Content End -----")
