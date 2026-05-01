from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from pathlib import Path
from api.config import API_TITLE, API_VERSION, API_DESCRIPTION, ALLOWED_ORIGINS, OUTPUT_DIR
from api.dependencies import get_pipeline, get_analyzer
from api.middleware import add_error_handlers
from api.endpoints import tryon, analyze, batch, status, history

# Resolve project root for static assets
project_root = Path(__file__).parent.parent

# Create main app instance
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION
)

# Apply CORS constraints
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Unified Error Handling
add_error_handlers(app)

# Serve generated images for frontend rendering
# Serve generated images and history vault for rendering
app.mount("/static/output", StaticFiles(directory=str(OUTPUT_DIR)), name="output")
app.mount("/static/history", StaticFiles(directory=str(Path(project_root) / "data" / "history")), name="history")

# Expose feature routers to prefix `/api/v1` namespace
app.include_router(tryon.router, prefix="/api/v1", tags=["Try-On"])
app.include_router(analyze.router, prefix="/api/v1", tags=["Analysis"])
app.include_router(batch.router, prefix="/api/v1", tags=["Batch"])
app.include_router(status.router, prefix="/api/v1", tags=["Jobs"])
app.include_router(history.router, prefix="/api/v1", tags=["History"])

from fastapi.responses import HTMLResponse

@app.get("/", tags=["Health"], response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>Virtual Try-On System</title>
            <style>
                body { font-family: sans-serif; text-align: center; padding-top: 50px; background: #f4f7f6; }
                .card { background: white; padding: 40px; border-radius: 12px; display: inline-block; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                h1 { color: #2c3e50; }
                .btn { background: #3498db; color: white; padding: 15px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin-top: 20px; display: inline-block; }
                .btn:hover { background: #2980b9; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>👕 Virtual Try-On System</h1>
                <p>Backend API is <b>LIVE</b> and Healthy.</p>
                <p>Click the button below to open the Image Upload Tool.</p>
                <a href="/docs" class="btn">🚀 OPEN TESTING TOOL</a>
            </div>
        </body>
    </html>
    """

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "version": API_VERSION
    }
