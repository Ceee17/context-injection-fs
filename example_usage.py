"""
Contoh script untuk menggunakan RAG Processing Backend API
Migrasi dari Google Colab ke Backend API
"""

import requests
import json

# Base URL API
BASE_URL = "http://localhost:8000"

def test_connection():
    """Test koneksi ke API"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API Connection: OK")
            return True
        else:
            print("❌ API Connection: Failed")
            return False
    except Exception as e:
        print(f"❌ API Connection Error: {str(e)}")
        return False

def extract_pdf_simple(pdf_path):
    """Ekstraksi PDF sederhana"""
    try:
        with open(pdf_path, 'rb') as file:
            files = {'file': file}
            response = requests.post(f"{BASE_URL}/extract/pdf", files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ PDF Extraction: {result['filename']}")
            print(f"   Text length: {result['text_length']} characters")
            return result
        else:
            print(f"❌ PDF Extraction Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ PDF Extraction Error: {str(e)}")
        return None

def extract_pdf_per_bab(pdf_path, bab_list, offset=18):
    """Ekstraksi PDF per bab (seperti di Google Colab)"""
    try:
        with open(pdf_path, 'rb') as file:
            files = {'file': file}
            data = {
                'bab_list': json.dumps(bab_list),
                'offset': offset
            }
            response = requests.post(f"{BASE_URL}/extract/pdf-per-bab", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Per-Bab Extraction: {result['total_babs']} babs")
            print(f"   Total characters: {result['total_characters']}")
            return result
        else:
            print(f"❌ Per-Bab Extraction Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Per-Bab Extraction Error: {str(e)}")
        return None

def process_text_chunking(text, method="spacy", chunk_size=350, chunk_overlap=50):
    """Chunking teks"""
    try:
        payload = {
            "text": text,
            "method": method,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap
        }
        response = requests.post(f"{BASE_URL}/chunking/chunk-text", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Text Chunking: {result['statistics']['total_chunks']} chunks")
            print(f"   Method: {result['method_used']}")
            return result
        else:
            print(f"❌ Text Chunking Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Text Chunking Error: {str(e)}")
        return None

def generate_embeddings(texts):
    """Generate embeddings"""
    try:
        payload = {
            "texts": texts,
            "input_type": "search_document"
        }
        response = requests.post(f"{BASE_URL}/embedding/embed-texts", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Embedding Generation: {result['input_count']} embeddings")
            print(f"   Dimension: {result['embedding_dimension']}")
            return result
        else:
            print(f"❌ Embedding Generation Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Embedding Generation Error: {str(e)}")
        return None

def insert_to_database(chunks, table_name, base_metadata):
    """Insert chunks ke database"""
    try:
        payload = {
            "chunks": chunks,
            "table_name": table_name,
            "base_metadata": base_metadata,
            "generate_embeddings": True
        }
        response = requests.post(f"{BASE_URL}/insert/chunks", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Database Insert: {result['inserted_count']} chunks to {result['table_name']}")
            return result
        else:
            print(f"❌ Database Insert Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Database Insert Error: {str(e)}")
        return None

def full_pipeline(pdf_path, table_name, base_metadata, bab_list=None, offset=0):
    """Pipeline lengkap (seperti yang di Google Colab)"""
    try:
        with open(pdf_path, 'rb') as file:
            files = {'file': file}
            data = {
                'table_name': table_name,
                'base_metadata': json.dumps(base_metadata),
                'bab_list': json.dumps(bab_list) if bab_list else None,
                'offset': offset,
                'chunk_method': 'spacy',
                'chunk_size': 350,
                'chunk_overlap': 50,
                'generate_embeddings': True
            }
            response = requests.post(f"{BASE_URL}/pipeline/full-pipeline", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Full Pipeline Complete!")
            print(f"   Processing time: {result['total_processing_time']} seconds")
            print(f"   Chunks inserted: {result['insertion_summary']['inserted_count']}")
            return result
        else:
            print(f"❌ Full Pipeline Failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Full Pipeline Error: {str(e)}")
        return None

# Contoh penggunaan (sesuai dengan Google Colab code):
if __name__ == "__main__":
    print("🚀 Context Injection Processing Backend - Example Usage")
    print("=" * 50)
    
    # Test connection
    if not test_connection():
        exit(1)
    
    # Contoh data bab (dari Google Colab)
    bab_list = [
        {"bab": "I", "judul": "Belajar Pancasila dengan menyenangkan", "halaman_buku": 1},
        {"bab": "II", "judul": "Mengamalkan Pancasila untuk Kebahagiaan Bersama", "halaman_buku": 26},
        {"bab": "III", "judul": "Mengenal Norma, Hak, dan Kewajiban dalam Kehidupan Berbangsa dan Bernegara", "halaman_buku": 49},
        {"bab": "IV", "judul": "Belajar Bermusyawarah", "halaman_buku": 75},
        {"bab": "V", "judul": "Menghormati Perbedaan Budaya dan Agama dalam Kehidupan Sehari-hari", "halaman_buku": 93},
        {"bab": "VI", "judul": "Provinsiku Bagian dari Wilayah Negara Kesatuan Republik Indonesia", "halaman_buku": 115},
        {"bab": "VII", "judul": "Menjaga Persatuan dan Kesatuan dengan Gotong Royong", "halaman_bab": 135}
    ]
    
    # Metadata dasar (dari Google Colab)
    base_metadata = {
        "source": "blob",
        "file_id": "BS-PKN-K6",
        "subject": "pkn",
        "blobType": "text/plain",
        "book_name": "BS PKN 6.pdf",
        "grade_level": "6"
    }
    
    # Path ke file PDF (sesuaikan dengan lokasi file Anda)
    pdf_path = "path/to/your/pdf/file.pdf"
    
    print("\n📋 Example 1: Simple PDF Extraction")
    # result = extract_pdf_simple(pdf_path)
    
    print("\n📋 Example 2: Per-Bab PDF Extraction") 
    # result = extract_pdf_per_bab(pdf_path, bab_list, offset=18)
    
    print("\n📋 Example 3: Full Pipeline (Equivalent to Google Colab)")
    # result = full_pipeline(
    #     pdf_path=pdf_path,
    #     table_name="pkn_sentence",
    #     base_metadata=base_metadata,
    #     bab_list=bab_list,
    #     offset=18
    # )
    
    print("\n✨ Migration from Google Colab to Backend API completed!")
    print("📖 Use the examples above to process your PDF files")
    print("🔧 Adjust paths and metadata according to your needs")