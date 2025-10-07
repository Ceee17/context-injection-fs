import re
from typing import List, Dict, Any

class TextCleaner:
    """Service untuk membersihkan teks hasil ekstraksi PDF"""
    
    def __init__(self):
        pass
    
    def remove_headers(self, text: str) -> str:
        """Menghapus header seperti 'Bab X', 'Kelas VI', dsb"""
        lines = text.split("\n")
        lines = [line for line in lines if not (
            "Pendidikan Pancasila untuk SD/MI" in line or
            "Pendidikan Jasmani, Olahraga, dan Kesehatan untuk SD/MI" in line or
            "Pendidikan Jasmani, Olahraga, dan Kesehatan SD/MI" in line or
            line.strip().startswith("Bab ") or
            line.strip().endswith("Kelas I") or
            line.strip().endswith("Kelas II") or
            line.strip().endswith("Kelas III") or
            line.strip().endswith("Kelas IV") or
            line.strip().endswith("Kelas V") or
            line.strip().endswith("Kelas VI")
        )]
        return "\n".join(lines)
    
    def normalize_symbols(self, text: str) -> str:
        """Normalisasi simbol-simbol khusus"""
        # Replace bullet-like symbols with dash
        text = text.replace("⁍", "-")
        text = text.replace("\xa0", " ").replace("	", " ")
        return text
    
    def remove_figure_table_captions(self, text: str) -> str:
        """Hapus baris yang diawali Gambar/Tabel lalu diikuti angka"""
        lines = text.split("\n")
        cleaned = []
        for line in lines:
            if not re.match(r"^\s*(Gambar|Tabel)\s+\d+(\.\d+)?", line.strip()):
                cleaned.append(line)
        return "\n".join(cleaned)
    
    def remove_repeated_lines(self, text: str) -> str:
        """Menghapus baris yang berulang"""
        lines = text.split("\n")
        cleaned = []
        prev_line = ""
        for line in lines:
            if line.strip() != prev_line.strip():
                cleaned.append(line)
            prev_line = line
        return "\n".join(cleaned)
    
    def remove_duplicate_headings(self, text: str) -> str:
        """Menghapus heading duplikat seperti 'A. A.'"""
        return re.sub(r'\b([A-Z])\. \1\. ', r'\1. ', text)
    
    def remove_index_section(self, text: str) -> str:
        """Menghapus bagian indeks"""
        return re.sub(r'Indeks(.|\n)*?(?=Kunci\s+Jawaban|$)', '', text, flags=re.IGNORECASE)
    
    def remove_answer_keys_section(self, text: str) -> str:
        """Menghapus bagian kunci jawaban"""
        return re.sub(r'Kunci\s+Jawaban(.|\n)*$', '', text, flags=re.IGNORECASE)
    
    def clean_text(self, text: str) -> str:
        """Fungsi utama untuk membersihkan teks"""
        text = self.remove_headers(text)
        text = self.remove_duplicate_headings(text)
        text = self.remove_repeated_lines(text)
        text = self.normalize_symbols(text)
        text = self.remove_figure_table_captions(text)
        text = self.remove_index_section(text)
        text = self.remove_answer_keys_section(text)
        return text.strip()
    
    def extract_per_bab(self, pdf_document, bab_list: List[Dict], offset: int = 0) -> List[Dict[str, Any]]:
        """Ekstraksi teks per bab dari PDF document"""
        extracted_texts = []
        
        for i in range(len(bab_list)):
            bab = bab_list[i]
            start = bab["halaman_buku"] + offset  # Mulai dari isi (bukan cover)
            end = (bab_list[i + 1]["halaman_buku"] + offset - 1) if i + 1 < len(bab_list) else len(pdf_document)
            
            teks = ""
            for page_num in range(start, end):
                if page_num < len(pdf_document):
                    page = pdf_document.load_page(page_num)
                    teks += page.get_text() + "\n"
            
            konten_bersih = self.clean_text(teks)
            
            extracted_texts.append({
                "bab": bab["bab"],
                "judul": bab["judul"],
                "konten": konten_bersih,
                "halaman_mulai": start,
                "halaman_selesai": end - 1,
                "total_karakter": len(konten_bersih)
            })
        
        return extracted_texts

# Instance global untuk digunakan di router
text_cleaner = TextCleaner()

# Legacy functions for backward compatibility
def remove_headers(text: str) -> str:
    return text_cleaner.remove_headers(text)

def normalize_symbols(text: str) -> str:
    return text_cleaner.normalize_symbols(text)

def remove_figure_table_captions(text: str) -> str:
    return text_cleaner.remove_figure_table_captions(text)

def remove_repeated_lines(text: str) -> str:
    return text_cleaner.remove_repeated_lines(text)

def remove_duplicate_headings(text: str) -> str:
    return text_cleaner.remove_duplicate_headings(text)

def remove_index_section(text: str) -> str:
    return text_cleaner.remove_index_section(text)

def remove_answer_keys_section(text: str) -> str:
    return text_cleaner.remove_answer_keys_section(text)

def clean_text(text: str) -> str:
    return text_cleaner.clean_text(text)
