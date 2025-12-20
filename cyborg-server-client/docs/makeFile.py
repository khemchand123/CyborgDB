from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

text_content = """Hello Khem,
This is a sample PDF generated using Python.
You can add multiple lines easily.
ReportLab is fast and reliable.
"""

file_name = "khemchandAadharcard.pdf"

c = canvas.Canvas(file_name, pagesize=A4)
width, height = A4

x_margin = 1 * inch
y_margin = height - 1 * inch

text_obj = c.beginText(x_margin, y_margin)

for line in text_content.split("\n"):
    text_obj.textLine(line)

c.drawText(text_obj)
c.save()

print("PDF created successfully!")
