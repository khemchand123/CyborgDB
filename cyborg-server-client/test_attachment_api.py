import requests
import os
import io
import json

API_URL = "http://localhost:5555"

def test_health():
    print("Testing health check...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    assert response.json()["attachment_index_loaded"] is True

def test_upload_pdf():
    print("\nTesting PDF upload...")
    # Create a dummy PDF content
    from reportlab.pdfgen import canvas
    pdf_buffer = io.BytesIO()
    c = canvas.Canvas(pdf_buffer)
    c.drawString(100, 750, "This is a secret aadhar card document for Khem Chand.")
    c.drawString(100, 730, "Page 1 content here.")
    c.showPage()
    c.drawString(100, 750, "Page 2 content: Student score card details.")
    c.save()
    pdf_buffer.seek(0)
    
    files = {'file': ('test_aadhar.pdf', pdf_buffer, 'application/pdf')}
    data = {'document_type': 'aadhar card'}
    
    response = requests.post(f"{API_URL}/upload_attachment", files=files, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    return response.json()["file_id"]

def test_search_pdf(file_id):
    print("\nTesting PDF search and reconstruction...")
    payload = {
        "text": "secret aadhar card",
        "document_type": "aadhar card"
    }
    response = requests.post(f"{API_URL}/search_attachment", json=payload)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Document Type: {data.get('document_type')}")
        print(f"File Type: {data.get('file_type')}")
        print(f"Total Pages: {data.get('total_pages')}")
        print(f"Total Chunks: {data.get('total_chunks')}")
        
        import base64
        binary_data = base64.b64decode(data['attachment_binary'])
        with open("reconstructed_test.pdf", "wb") as f:
            f.write(binary_data)
        print("Reconstructed PDF saved to reconstructed_test.pdf")
    else:
        print(f"Error: {response.text}")
    assert response.status_code == 200

if __name__ == "__main__":
    try:
        test_health()
        file_id = test_upload_pdf()
        # Wait a bit for indexing if needed (though CyborgDB is usually fast)
        import time
        time.sleep(2)
        test_search_pdf(file_id)
        print("\nAll tests passed!")
    except Exception as e:
        print(f"\nTest failed: {e}")
