from fastapi import APIRouter, HTTPException, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from app.services.embedder import embedder
from app.core.supabase_client import supabase_client
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter()

class SingleTextEmbedInput(BaseModel):
    sentence_chunks: List[Dict[str, Any]]
    recursive_chunks: List[Dict[str, Any]]
    table_name: str
    metadata: Dict[str, Any] = {}

class Step3JsonInput(BaseModel):
    """Input model that matches Step 3 JSON output format"""
    chunks: List[Dict[str, Any]]  # From Step 3 JSON download
    total_chunks: int
    total_length: int
    created_at: str = ""
    table_name: str
    chunking_method: str = "sentence"  # Separate field, not in JSON
    metadata: Dict[str, Any] = {}


class ChapterEmbedInput(BaseModel):
    chapters: List[Dict[str, Any]]  # From step3 output
    table_name: str  # Base table name (will create _sentence and _recursive variants)
    metadata: Dict[str, Any] = {}


class EmbedInsertResponse(BaseModel):
    spacy_table: str
    recursive_table: str
    spacy_inserted_count: int
    recursive_inserted_count: int
    total_embeddings_generated: int
    embedding_dimension: int
    processing_time_seconds: float
    status: str


@router.get("/", response_class=HTMLResponse)
@router.get("/ui", response_class=HTMLResponse)
async def step4_ui():
    """
    Enhanced UI for embedding and database insertion with Step 3 JSON compatibility
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Step 4: Embed and Insert</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
            .container { margin: 20px 0; }
            .form-group { margin: 15px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, textarea, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
            textarea { height: 200px; font-family: monospace; }
            button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin: 5px 5px 5px 0; }
            button:hover { background: #0056b3; }
            .secondary { background: #6c757d; }
            .secondary:hover { background: #545b62; }
            .result { background: #f8f9fa; padding: 15px; border-radius: 4px; margin: 15px 0; border-left: 4px solid #007bff; }
            .error { border-left-color: #dc3545; background: #f8d7da; }
            .success { border-left-color: #28a745; background: #d4edda; }
            small { color: #6c757d; display: block; margin-top: 5px; }
            .metadata-card { background: #f0f7ff; border: 1px solid #cfe2ff; border-radius: 6px; padding: 15px; margin: 20px 0; }
            .metadata-card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
            .readonly-badge { font-size: 12px; background: #0056b3; color: white; padding: 3px 8px; border-radius: 999px; }
            .metadata-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
            .metadata-item { background: #fff; border: 1px solid #dde6f3; border-radius: 4px; padding: 10px; }
            .metadata-label { display: block; font-size: 12px; text-transform: uppercase; color: #5f6b7a; margin-bottom: 4px; letter-spacing: 0.5px; }
            .metadata-value { font-size: 15px; color: #1b2b3a; word-break: break-word; }
            .metadata-warning { color: #c0392b; font-size: 13px; margin-top: 10px; }
            .hint { color: #6c757d; font-size: 13px; }
        </style>
    </head>
    <body>
        <div style="background: #007bff; color: white; padding: 15px; margin: -20px -20px 20px -20px; border-radius: 0;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h1 style="margin: 0;">🚀 Step 4: Embed and Insert to Database</h1>
                <div>
                    <a href="/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">🏠 Home</a>
                    <a href="/step3/ui" style="color: white; text-decoration: none; margin: 0 10px; padding: 8px 15px; background: rgba(255,255,255,0.2); border-radius: 4px;">← Step 3</a>
                </div>
            </div>
        </div>
        
        <p>Generate embeddings from your chunks and insert them into the Supabase database.</p>
        
        <div class="container">
            <h3>📋 Use Step 3 JSON Output</h3>
            <p>Paste the JSON you downloaded from Step 3 here:</p>
                
            <div class="form-group">
                <label for="simpleJson">Step 3 JSON Output:</label>
                <textarea id="simpleJson" placeholder='Paste your Step 3 JSON here, e.g.:
{
  "chunks": [
    {
      "id": 1,
      "text": "Your chunk text here...",
      "chunk_number": 1,
      "start_index": 0,
      "end_index": 100,
      "character_count": 100
    }
  ],
  "total_chunks": 953,
  "total_length": 290881,
  "created_at": "2025-10-07T04:08:32.154Z"
}'></textarea>
            </div>

            <div class="metadata-card">
                <div class="metadata-card-header">
                    <h4 style="margin: 0;">📝 Document Metadata</h4>
                    <span class="readonly-badge">Read-only · captured in Steps 1 &amp; 3</span>
                </div>
                <div class="metadata-grid">
                    <div class="metadata-item">
                        <span class="metadata-label">Subject</span>
                        <span class="metadata-value" id="displaySubject">—</span>
                    </div>
                    <div class="metadata-item">
                        <span class="metadata-label">Grade Level</span>
                        <span class="metadata-value" id="displayGrade">—</span>
                    </div>
                    <div class="metadata-item">
                        <span class="metadata-label">E-book Title</span>
                        <span class="metadata-value" id="displayEbook">—</span>
                    </div>
                    <div class="metadata-item">
                        <span class="metadata-label">File Name</span>
                        <span class="metadata-value" id="displayFile">—</span>
                    </div>
                    <div class="metadata-item">
                        <span class="metadata-label">Chunking Method</span>
                        <span class="metadata-value" id="displayChunkMethod">—</span>
                    </div>
                </div>
                <div class="metadata-warning" id="metadataWarning" style="display: none;">
                    Chunking method not detected yet. Run Step 3 and choose a method before embedding.
                </div>
            </div>

            <div class="form-group">
                <label for="simpleTableName">Supabase Table:</label>
                <select id="simpleTableName">
                    <option value="">Loading tables...</option>
                </select>
                <small class="hint">Tables are fetched from Supabase. Choose “Use custom table name” if you need to type a new one.</small>
            </div>

            <div class="form-group" id="customTableContainer" style="display: none;">
                <label for="customTableName">Custom Table Name:</label>
                <input type="text" id="customTableName" placeholder="Enter table name, e.g., my_document" />
            </div>

            <button onclick="processSimple()">🚀 Generate Embeddings & Insert</button>
            <button onclick="clearSimple()" class="secondary">Clear</button>
        </div>
        
        <div id="result"></div>
        
        <div style="margin-top: 30px; padding: 20px; background: #f8f9fa; border-radius: 4px;">
            <h4>📖 Instructions:</h4>
            <ul>
                <li><strong>Step 3 JSON:</strong> Paste the JSON download produced after chunking.</li>
                <li><strong>Metadata:</strong> Review the read-only context captured in Step 1.</li>
                <li><strong>Chunking Method:</strong> Saved automatically from your Step 3 selection.</li>
                <li><strong>Supabase Table:</strong> Pick an existing table or choose the custom option to type a new one.</li>
                <li><strong>Results:</strong> You will see embedding counts and database confirmation.</li>
            </ul>
            
            <h4>📝 Metadata Tips:</h4>
            <ul>
                <li><strong>Subject:</strong> Derived from the file name prefix (e.g., <code>pjok</code>).</li>
                <li><strong>Grade Level:</strong> Parsed from the file name (e.g., <code>6</code>).</li>
                <li><strong>E-book Title:</strong> Everything after the grade in the file name.</li>
                <li><strong>Chunking Method:</strong> Comes from the method you chose when chunking in Step 3.</li>
            </ul>
            
            <div style="margin-top: 20px; padding: 15px; background: #e7f3ff; border-radius: 4px;">
                <h4>🎯 Next Steps After Processing:</h4>
                <p>Once your embeddings are stored, you can use them for:</p>
                <ul>
                    <li>Semantic search and document retrieval</li>
                    <li>Question-answering systems</li>
                    <li>Document similarity analysis</li>
                    <li>RAG (Retrieval-Augmented Generation) applications</li>
                </ul>
            </div>
        </div>

        <script>
            const metadataStorageKey = 'ciPipelineMetadata';
            const metadataState = {
                subject_name: '',
                grade_level: '',
                ebook_title: '',
                file_name: '',
                chunk_method: ''
            };

            const metadataDisplays = {
                subject: document.getElementById('displaySubject'),
                grade: document.getElementById('displayGrade'),
                ebook: document.getElementById('displayEbook'),
                file: document.getElementById('displayFile'),
                chunk: document.getElementById('displayChunkMethod')
            };
            const metadataWarning = document.getElementById('metadataWarning');
            const tableSelect = document.getElementById('simpleTableName');
            const customTableContainer = document.getElementById('customTableContainer');
            const customTableInput = document.getElementById('customTableName');

            function readStoredMetadata() {
                try {
                    const stored = localStorage.getItem(metadataStorageKey);
                    return stored ? JSON.parse(stored) : {};
                } catch (error) {
                    console.warn('Unable to load metadata for Step 4:', error);
                    return {};
                }
            }

            function formatChunkMethod(method) {
                switch (method) {
                    case 'sentence':
                        return 'Sentence-based Chunking';
                    case 'recursive':
                        return 'Recursive Character Chunking';
                    case 'both':
                        return 'Combined (Sentence + Recursive)';
                    default:
                        return method || '';
                }
            }

            function updateMetadataDisplay() {
                if (metadataDisplays.subject) {
                    metadataDisplays.subject.textContent = metadataState.subject_name || '—';
                }
                if (metadataDisplays.grade) {
                    metadataDisplays.grade.textContent = metadataState.grade_level || '—';
                }
                if (metadataDisplays.ebook) {
                    metadataDisplays.ebook.textContent = metadataState.ebook_title || '—';
                }
                if (metadataDisplays.file) {
                    metadataDisplays.file.textContent = metadataState.file_name || '—';
                }
                if (metadataDisplays.chunk) {
                    metadataDisplays.chunk.textContent = metadataState.chunk_method
                        ? formatChunkMethod(metadataState.chunk_method)
                        : 'Not captured yet — run Step 3 and choose a method';
                }
                if (metadataWarning) {
                    metadataWarning.style.display = metadataState.chunk_method ? 'none' : 'block';
                }
            }

            function loadMetadataFromStorage() {
                const stored = readStoredMetadata();
                metadataState.subject_name = stored.subject_name || '';
                metadataState.grade_level = stored.grade_level || '';
                metadataState.ebook_title = stored.ebook_title || '';
                metadataState.file_name = stored.file_name || '';
                metadataState.chunk_method = stored.chunk_method || '';
                updateMetadataDisplay();
            }

            async function loadSupabaseTables() {
                if (!tableSelect) {
                    return;
                }

                tableSelect.disabled = true;
                tableSelect.innerHTML = '<option value="">Loading tables...</option>';

                try {
                    const response = await fetch('/step4/database-info');
                    if (!response.ok) {
                        throw new Error('Failed to fetch tables');
                    }

                    const data = await response.json();
                    const tables = Array.isArray(data.available_tables) ? data.available_tables : [];

                    tableSelect.innerHTML = '';

                    if (tables.length === 0) {
                        const emptyOption = document.createElement('option');
                        emptyOption.value = '';
                        emptyOption.textContent = 'No tables found';
                        tableSelect.appendChild(emptyOption);
                    } else {
                        const placeholder = document.createElement('option');
                        placeholder.value = '';
                        placeholder.textContent = 'Select a table';
                        tableSelect.appendChild(placeholder);

                        tables.forEach((tableName) => {
                            const option = document.createElement('option');
                            option.value = tableName;
                            option.textContent = tableName;
                            tableSelect.appendChild(option);
                        });
                    }

                    const customOption = document.createElement('option');
                    customOption.value = '__custom__';
                    customOption.textContent = '➕ Use custom table name';
                    tableSelect.appendChild(customOption);
                } catch (error) {
                    console.warn('Unable to load tables:', error);
                    tableSelect.innerHTML = '';

                    const errorOption = document.createElement('option');
                    errorOption.value = '';
                    errorOption.textContent = 'Unable to load tables';
                    tableSelect.appendChild(errorOption);

                    const customOption = document.createElement('option');
                    customOption.value = '__custom__';
                    customOption.textContent = '➕ Use custom table name';
                    tableSelect.appendChild(customOption);
                } finally {
                    tableSelect.disabled = false;
                }
            }

            if (tableSelect) {
                tableSelect.addEventListener('change', (event) => {
                    if (event.target.value === '__custom__') {
                        if (customTableContainer) {
                            customTableContainer.style.display = 'block';
                        }
                        if (customTableInput) {
                            customTableInput.focus();
                        }
                    } else {
                        if (customTableContainer) {
                            customTableContainer.style.display = 'none';
                        }
                        if (customTableInput) {
                            customTableInput.value = '';
                        }
                    }
                });
            }

            async function processSimple() {
                const jsonText = document.getElementById('simpleJson').value.trim();
                const selectedTable = tableSelect ? tableSelect.value : '';
                const customTableName = customTableInput ? customTableInput.value.trim() : '';

                if (!jsonText) {
                    showResult('Please provide the JSON data produced in Step 3.', 'error');
                    return;
                }

                if (!selectedTable) {
                    showResult('Please select a Supabase table or choose the custom option.', 'error');
                    return;
                }

                let tableName = selectedTable;
                if (selectedTable === '__custom__') {
                    if (!customTableName) {
                        showResult('Enter a custom table name to proceed.', 'error');
                        return;
                    }
                    tableName = customTableName;
                }

                if (!metadataState.chunk_method) {
                    showResult('Chunking method not detected. Revisit Step 3, select a method, and generate chunks before embedding.', 'error');
                    return;
                }

                try {
                    const jsonData = JSON.parse(jsonText);
                    jsonData.table_name = tableName;
                    jsonData.chunking_method = metadataState.chunk_method;
                    jsonData.metadata = {
                        subject_name: metadataState.subject_name || null,
                        grade_level: metadataState.grade_level || null,
                        ebook_title: metadataState.ebook_title || null,
                        file_name: metadataState.file_name || null,
                        chunk_method: metadataState.chunk_method || null
                    };

                    showResult('Processing embeddings... This may take a few moments.', 'info');

                    const response = await fetch('/step4/embed-simple', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(jsonData)
                    });

                    const result = await response.json();

                    if (response.ok) {
                        const methodLabel = formatChunkMethod(result.method_used || metadataState.chunk_method);
                        showResult(`
                            <h4>✅ Success!</h4>
                            <p><strong>Message:</strong> ${result.message}</p>
                            <p><strong>Chunks Processed:</strong> ${result.chunks_inserted}</p>
                            <p><strong>Table:</strong> ${result.table_name}</p>
                            <p><strong>Chunking Method:</strong> ${methodLabel}</p>
                            <p><strong>Subject:</strong> ${result.metadata?.subject_name || metadataState.subject_name || 'Not specified'}</p>
                            <p><strong>Grade Level:</strong> ${result.metadata?.grade_level || metadataState.grade_level || 'Not specified'}</p>
                            <p><strong>E-book Title:</strong> ${result.metadata?.ebook_title || metadataState.ebook_title || 'Not specified'}</p>
                            <p><strong>File Name:</strong> ${result.metadata?.file_name || metadataState.file_name || 'Not specified'}</p>
                            <p><strong>Total Length:</strong> ${result.total_length || 'N/A'}</p>
                            <div style="margin-top: 15px; padding: 10px; background: #e7f3ff; border-radius: 4px;">
                                <strong>🎉 Your document is ready for semantic search!</strong><br>
                                <small>You can now build applications that search and retrieve relevant chunks from your database.</small>
                            </div>
                        `, 'success');
                    } else {
                        showResult(`❌ Error: ${result.detail || 'Unknown error'}`, 'error');
                    }
                } catch (error) {
                    showResult(`❌ Error: ${error.message}`, 'error');
                }
            }

            function clearSimple() {
                document.getElementById('simpleJson').value = '';
                if (tableSelect && tableSelect.options.length) {
                    tableSelect.selectedIndex = 0;
                }
                if (customTableContainer) {
                    customTableContainer.style.display = 'none';
                }
                if (customTableInput) {
                    customTableInput.value = '';
                }
                clearResult();
            }

            function clearResult() {
                const resultDiv = document.getElementById('result');
                if (resultDiv) {
                    resultDiv.innerHTML = '';
                }
            }

            function showResult(message, type = 'info') {
                const resultDiv = document.getElementById('result');
                if (!resultDiv) {
                    return;
                }
                const className = type === 'error' ? 'result error' : type === 'success' ? 'result success' : 'result';
                resultDiv.innerHTML = `<div class="${className}">${message}</div>`;
                resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }

            loadMetadataFromStorage();
            loadSupabaseTables();
        </script>
    </body>
    </html>
    """


@router.post("/embed-simple")
async def embed_and_insert_simple(data: Step3JsonInput):
    """
    Generate embeddings and insert from Step 3 JSON format.
    This accepts the direct JSON download from Step 3.
    """
    try:
        # Generate embeddings for the chunks
        vectors = embedder.generate_embeddings([chunk["text"] for chunk in data.chunks])
        
        # Prepare data for insertion
        chunk_data = []
        for i, (chunk, vector) in enumerate(zip(data.chunks, vectors)):
            chunk_data.append({
                "content": chunk["text"],
                "embedding": vector,
                "metadata": {
                    **data.metadata,
                    "method": data.chunking_method,
                    "chunk_number": chunk.get("chunk_number", i + 1),
                    "start_index": chunk.get("start_index", 0),
                    "end_index": chunk.get("end_index", len(chunk["text"])),
                    "character_count": chunk.get("character_count", len(chunk["text"])),
                    "total_chunks": data.total_chunks,
                    "total_length": data.total_length,
                    "created_at": data.created_at
                }
            })
        
        # Insert into database
        result = supabase_client.insert_chunks(chunk_data, data.table_name)
        
        return {
            "status": "success",
            "message": f"Successfully processed {len(data.chunks)} chunks using {data.chunking_method} method",
            "chunks_inserted": len(chunk_data),
            "table_name": data.table_name,
            "method_used": data.chunking_method,
            "total_chunks": data.total_chunks,
            "total_length": data.total_length,
            "created_at": data.created_at,
            "metadata": data.metadata,
            "database_result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in embedding process: {str(e)}")

@router.post("/embed-and-insert", response_model=EmbedInsertResponse)
async def embed_and_insert_single_text(input_data: SingleTextEmbedInput):
    """
    Step 4A: Generate embeddings and insert to database
    
    Input: Chunks from step 3A
    Output: Inserts to two tables: {table_name}_sentence and {table_name}_recursive
    """
    
    import time
    start_time = time.time()
    
    try:
        if not input_data.sentence_chunks or not input_data.recursive_chunks:
            raise HTTPException(status_code=400, detail="Both sentence and recursive chunks are required")
        
        # Prepare table names
        sentence_table = f"{input_data.table_name}_sentence"
        recursive_table = f"{input_data.table_name}_recursive"
        
        logger.info(f"Processing embeddings for {len(input_data.sentence_chunks)} sentence and {len(input_data.recursive_chunks)} recursive chunks")
        
        # Process sentence chunks
        sentence_texts = [chunk["text"] for chunk in input_data.sentence_chunks]
        sentence_embeddings = embedder.embed_texts(sentence_texts)
        
        sentence_insert_data = []
        for i, chunk in enumerate(input_data.sentence_chunks):
            chunk_metadata = {
                **input_data.metadata,
                "chunk_method": "sentence",
                "chunk_id": chunk.get("chunk_id", i + 1),
                "line_from": chunk.get("line_from", 0),
                "line_to": chunk.get("line_to", 0),
                "character_count": chunk.get("character_count", len(chunk["text"])),
                "word_count": chunk.get("word_count", len(chunk["text"].split()))
            }
            
            sentence_insert_data.append({
                "content": chunk["text"],
                "metadata": chunk_metadata,
                "embedding": sentence_embeddings[i] if i < len(sentence_embeddings) else None
            })
        
        # Process recursive chunks
        recursive_texts = [chunk["text"] for chunk in input_data.recursive_chunks]
        recursive_embeddings = embedder.embed_texts(recursive_texts)
        
        recursive_insert_data = []
        for i, chunk in enumerate(input_data.recursive_chunks):
            chunk_metadata = {
                **input_data.metadata,
                "chunk_method": "recursive",
                "chunk_id": chunk.get("chunk_id", i + 1),
                "line_from": chunk.get("line_from", 0),
                "line_to": chunk.get("line_to", 0),
                "character_count": chunk.get("character_count", len(chunk["text"])),
                "word_count": chunk.get("word_count", len(chunk["text"].split()))
            }
            
            recursive_insert_data.append({
                "content": chunk["text"],
                "metadata": chunk_metadata,
                "embedding": recursive_embeddings[i] if i < len(recursive_embeddings) else None
            })
        
        # Insert to database
        supabase_client.insert_chunks(sentence_insert_data, sentence_table)
        supabase_client.insert_chunks(recursive_insert_data, recursive_table)
        
        end_time = time.time()
        processing_time = round(end_time - start_time, 2)
        
        embedding_dimension = len(sentence_embeddings[0]) if sentence_embeddings else 0
        total_embeddings = len(sentence_embeddings) + len(recursive_embeddings)
        
        logger.info(f"Successfully inserted {len(sentence_insert_data)} sentence and {len(recursive_insert_data)} recursive chunks")
        
        return EmbedInsertResponse(
            spacy_table=sentence_table,
            recursive_table=recursive_table,
            spacy_inserted_count=len(sentence_insert_data),
            recursive_inserted_count=len(recursive_insert_data),
            total_embeddings_generated=total_embeddings,
            embedding_dimension=embedding_dimension,
            processing_time_seconds=processing_time,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error in embed_and_insert: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Embedding error: {str(e)}")

@router.get("/database-info")
async def get_database_info():
    """
    Get information about database tables and structure
    """
    try:
        tables = supabase_client.get_available_tables()
        
        return {
            "available_tables": tables,
            "table_naming": "Tables are created as {table_name}_sentence and {table_name}_recursive",
            "table_structure": {
                "content": "TEXT - The chunk content",
                "metadata": "JSONB - Chapter and chunk metadata",
                "embedding": "vector(1024) - Cohere embeddings"
            },
            "embedding_model": "embed-multilingual-v3.0",
            "embedding_dimension": 1024
        }
    except Exception as e:
        return {
            "error": str(e),
            "note": "Database connection issue"
        }

@router.post("/test-connection")
async def test_database_connection():
    """
    Test database and embedding service connections
    """
    try:
        # Test database
        db_status = supabase_client.test_connection()
        
        # Test embedding service
        test_embedding = embedder.embed_single_text("test")
        embed_status = len(test_embedding) > 0
        
        return {
            "database_connection": "success" if db_status else "failed",
            "embedding_service": "success" if embed_status else "failed",
            "embedding_dimension": len(test_embedding) if embed_status else 0,
            "overall_status": "ready" if (db_status and embed_status) else "error"
        }
    except Exception as e:
        return {
            "database_connection": "failed",
            "embedding_service": "failed",
            "error": str(e),
            "overall_status": "error"
        }

@router.get("/help")
async def get_step4_help():
    """
    Help guide for Step 4: Embedding & Database Storage
    """
    return {
        "step": 4,
        "title": "Embedding & Database Storage",
        "description": "Generate vector embeddings and store chunks in database for semantic search",
        "input_from": "Step 3 (text chunks)",
        "endpoints": {
            "/embed-simple": {
                "description": "Simple embedding from Step 3 JSON format",
                "input": "Step 3 JSON output + table name + chunking method + metadata",
                "output": "Database insertion results with statistics",
                "use_case": "Complete workflow for copy-paste from Step 3"
            },
            "/ui": {
                "description": "User-friendly web interface",
                "input": "Step 3 JSON via copy-paste with method selection and metadata",
                "output": "Embedded data stored in database",
                "use_case": "Easy manual workflow for thesis presentation"
            }
        },
        "workflow": [
            "1. Copy JSON from Step 3",
            "2. Select chunking method used",
            "3. Enter table name",
            "4. Generate embeddings and store in database"
        ],
        "technical_details": {
            "embedding_model": "Cohere embed-multilingual-v3.0",
            "embedding_dimension": 1024,
            "database": "PostgreSQL with pgvector extension"
        }
    }