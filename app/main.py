from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.routers import step1_extract, step2_preprocess, step3_chunk, step4_embed_insert

app = FastAPI(
    title="RAG Processing Pipeline",
    description="Simple step-by-step pipeline: Extract → Preprocess → Chunk → Embed & Insert",
    version="1.0.0"
)

# Simple step-by-step pipeline
app.include_router(step1_extract.router, prefix="/step1", tags=["Step 1: Extract PDF"])
app.include_router(step2_preprocess.router, prefix="/step2", tags=["Step 2: Clean Text"])
app.include_router(step3_chunk.router, prefix="/step3", tags=["Step 3: Chunk Text"])
app.include_router(step4_embed_insert.router, prefix="/step4", tags=["Step 4: Embed & Store"])

@app.get("/")
def root():
    return {
        "message": "RAG Processing Pipeline 🚀",
        "description": "Transform PDF documents into searchable vector embeddings",
        "workflow": {
            "step1": {
                "title": "Extract PDF Text",
                "api": "/step1/extract-pdf or /step1/extract-by-chapter",
                "ui": "/step1/ui (upload PDF and copy text)"
            },
            "step2": {
                "title": "Clean Text",
                "api": "/step2/clean-chapters or /step2/simple-clean",
                "ui": "/step2/ui (copy-paste interface)"
            },
            "step3": {
                "title": "Chunk Text", 
                "api": "/step3/chunk-chapters or /step3/simple-chunk",
                "ui": "/step3/ui (copy-paste interface)"
            },
            "step4": {
                "title": "Embed & Store",
                "api": "/step4/embed-and-insert or /step4/simple-embed", 
                "ui": "/step4/ui (copy-paste interface)"
            }
        },
        "quick_start": {
            "easy_workflow": "Use the /ui endpoints for copy-paste workflow",
            "api_workflow": "Use /docs for full API documentation",
            "step_by_step": [
                "1. Extract: Upload PDF → get text",
                "2. Clean: Copy text → clean it → copy result", 
                "3. Chunk: Copy cleaned text → chunk it → copy chunks",
                "4. Embed: Copy chunks → embed & store in database"
            ]
        }
    }

@app.get("/ui", response_class=HTMLResponse)
async def get_main_ui():
    """
    Main UI dashboard with links to all step interfaces
    """
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>RAG Processing Pipeline</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; margin: -30px -30px 30px -30px; border-radius: 8px 8px 0 0; text-align: center; }
            .step-card { background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 20px; margin: 15px 0; border-radius: 8px; }
            .step-title { color: #2c3e50; font-size: 18px; font-weight: bold; margin-bottom: 10px; }
            .step-desc { color: #6c757d; margin-bottom: 15px; }
            .btn { display: inline-block; background-color: #007bff; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px; margin: 5px; }
            .btn:hover { background-color: #0056b3; }
            .btn-ui { background-color: #28a745; }
            .btn-ui:hover { background-color: #218838; }
            .workflow { background-color: #e7f3ff; padding: 15px; border-radius: 4px; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 RAG Processing Pipeline</h1>
                <p>Transform PDF documents into searchable vector embeddings</p>
            </div>
            
            <div class="workflow">
                <h3>📋 How it works:</h3>
                <p><strong>PDF → Extract Text → Clean Text → Split into Chunks → Generate Embeddings → Store in Database</strong></p>
                <p>Each step has both API endpoints (for programmatic use) and user-friendly interfaces (for easy copy-paste workflow).</p>
            </div>
            
            <div class="step-card">
                <div class="step-title">📄 Step 1: Extract PDF Text</div>
                <div class="step-desc">Upload your PDF and extract text either as raw content or organized by chapters.</div>
                <a href="/docs#/Step%201%3A%20Extract%20PDF/extract_pdf_simple_step1_extract_pdf_post" class="btn">📋 API Documentation</a>
                <a href="/step1/ui" class="btn btn-ui">�️ User Interface</a>
            </div>
            
            <div class="step-card">
                <div class="step-title">🧹 Step 2: Clean Text</div>
                <div class="step-desc">Clean extracted text to remove unwanted characters and formatting.</div>
                <a href="/docs#/Step%202%3A%20Clean%20Text/clean_chapter_texts_step2_clean_chapters_post" class="btn">📋 API Documentation</a>
                <a href="/step2/ui" class="btn btn-ui">🖥️ User Interface</a>
            </div>
            
            <div class="step-card">
                <div class="step-title">⚡ Step 3: Chunk Text</div>
                <div class="step-desc">Split cleaned text into smaller chunks for better processing and embedding.</div>
                <a href="/docs#/Step%203%3A%20Chunk%20Text/simple_chunk_text_step3_simple_chunk_post" class="btn">📋 API Documentation</a>
                <a href="/step3/ui" class="btn btn-ui">🖥️ User Interface</a>
            </div>
            
            <div class="step-card">
                <div class="step-title">🎯 Step 4: Embed & Store</div>
                <div class="step-desc">Generate vector embeddings and store them in the database for semantic search.</div>
                <a href="/docs#/Step%204%3A%20Embed%20%26%20Store/simple_embed_and_insert_step4_simple_embed_post" class="btn">📋 API Documentation</a>
                <a href="/step4/ui" class="btn btn-ui">🖥️ User Interface</a>
            </div>
            
            <div style="margin-top: 30px; padding: 20px; background-color: #fff3cd; border-radius: 8px;">
                <h3>🎯 Quick Start Guide:</h3>
                <ol>
                    <li><strong>For Easy Use:</strong> Use the "User Interface" buttons above for a copy-paste workflow</li>
                    <li><strong>For API Integration:</strong> Use the "API Documentation" links or visit <a href="/docs">/docs</a></li>
                    <li><strong>Navigation:</strong> Each step UI has navigation to go back/forward between steps</li>
                </ol>
                
                <h4>💡 Copy-Paste Workflow (Perfect for Thesis Demo):</h4>
                <p><strong>Step 1</strong> (extract) → Copy text → <strong>Step 2</strong> (clean) → Copy cleaned text → <strong>Step 3</strong> (chunk) → Copy chunks → <strong>Step 4</strong> (embed & store)</p>
                
                <h4>✨ UI Features:</h4>
                <ul>
                    <li><strong>Navigation:</strong> Each step has Home, Previous, and Next buttons</li>
                    <li><strong>Simplified:</strong> Removed complex features, focused on core workflow</li>
                    <li><strong>Metadata:</strong> Step 4 includes subject, grade level, and filename fields</li>
                    <li><strong>Preview:</strong> Step 3 has chunk preview modals for better visualization</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """
    
    return HTMLResponse(content=html_content)
