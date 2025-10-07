import fitz  # PyMuPDF

class PDFExtractor:
    """Service untuk ekstraksi teks dari file PDF menggunakan PyMuPDF"""
    
    def __init__(self):
        pass
    
    async def extract_text_from_bytes(self, pdf_bytes: bytes) -> str:
        """
        Ekstrak teks dari PDF dalam bentuk bytes
        
        Args:
            pdf_bytes: PDF file dalam bentuk bytes
            
        Returns:
            str: Teks yang diekstrak dari PDF
        """
        try:
            # Buka PDF dari bytes
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            extracted_text = ""
            
            # Iterasi setiap halaman
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                page_text = page.get_text()
                extracted_text += f"\n--- Halaman {page_num + 1} ---\n"
                extracted_text += page_text
                extracted_text += "\n"
            
            pdf_document.close()
            
            return extracted_text.strip()
            
        except Exception as e:
            raise Exception(f"Error saat ekstraksi PDF: {str(e)}")
    
    async def extract_metadata(self, pdf_bytes: bytes) -> dict:
        """
        Ekstrak metadata dari PDF
        
        Args:
            pdf_bytes: PDF file dalam bentuk bytes
            
        Returns:
            dict: Metadata PDF
        """
        try:
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            metadata = {
                "title": pdf_document.metadata.get("title", ""),
                "author": pdf_document.metadata.get("author", ""),
                "subject": pdf_document.metadata.get("subject", ""),
                "creator": pdf_document.metadata.get("creator", ""),
                "producer": pdf_document.metadata.get("producer", ""),
                "creation_date": pdf_document.metadata.get("creationDate", ""),
                "modification_date": pdf_document.metadata.get("modDate", ""),
                "page_count": len(pdf_document),
                "encrypted": pdf_document.is_encrypted
            }
            
            pdf_document.close()
            
            return metadata
            
        except Exception as e:
            raise Exception(f"Error saat ekstraksi metadata: {str(e)}")

# Instance global untuk digunakan di router
pdf_extractor = PDFExtractor()