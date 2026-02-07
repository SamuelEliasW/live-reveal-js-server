# Server Implementation - Samuel (ThatOneSchmu) - 2026-01-06
# This server serves a reveal.js presentation based on a markdown file. It processes the markdown to handle images, supports live reloading, and allows for an embedded configuration in the markdown.

import json
import re
import shutil
import tempfile
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Query, WebSocket
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.websockets import WebSocketDisconnect
from watchfiles import awatch

from image_processor import ImageProcessor

# === Constants ===
BASE_DIR = Path(__file__).parent.resolve()
TEMP_IMAGE_DIR = Path(tempfile.mkdtemp(prefix="reveal_images_"))
print(f"Temporary image directory: {TEMP_IMAGE_DIR}")

# Config extraction pattern
CONFIG_PATTERN = re.compile(r'<!--\s*config\s*\n(.*?)\n-->', re.DOTALL)

# === Application State ===
@dataclass
class LiveReloadState:
    """Holds live reload state."""
    file_path: Path | None = None
live_reload_state = LiveReloadState()

# === Lifespan Management ===
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown."""
    yield
    # Cleanup on shutdown
    try:
        shutil.rmtree(TEMP_IMAGE_DIR)
        print(f"Cleaned up temporary image directory: {TEMP_IMAGE_DIR}")
    except Exception as e:
        print(f"Warning: Could not clean up temp directory: {e}")

app = FastAPI(lifespan=lifespan)

# Mount static files for reveal.js assets
app.mount("/dist", StaticFiles(directory=BASE_DIR / "dist"), name="dist")
app.mount("/plugin", StaticFiles(directory=BASE_DIR / "plugin"), name="plugin")
app.mount("/temp_images", StaticFiles(directory=TEMP_IMAGE_DIR), name="temp_images")
app.mount("/css", StaticFiles(directory=BASE_DIR / "css"), name="css")

# Serve CSS files from root directory
@app.get("/{filename}.css")
async def serve_css(filename: str) -> FileResponse:
    """Serve CSS files from the root directory."""
    css_path = BASE_DIR / f"{filename}.css"
    if css_path.exists():
        return FileResponse(css_path, media_type="text/css")
    raise HTTPException(status_code=404, detail="CSS file not found")

# Serve JS files from root directory
@app.get("/{filename}.js")
async def serve_js(filename: str) -> FileResponse:
    """Serve JavaScript files from the root directory."""
    js_path = BASE_DIR / f"{filename}.js"
    if js_path.exists():
        return FileResponse(js_path, media_type="application/javascript")
    raise HTTPException(status_code=404, detail="JS file not found")

# === Helper Functions ===
def load_markdown(file_path: Path) -> str:
    """Load and process markdown content from file."""
    md_content = file_path.read_text(encoding="utf-8")
    
    # Process images: copy to temp directory and rewrite paths
    processor = ImageProcessor(str(file_path), str(TEMP_IMAGE_DIR))
    md_content = processor.process(md_content)
    
    return md_content

def extract_embedded_config(md_content: str) -> tuple[str, str | None]:
    """Extract embedded config from markdown and return cleaned content with config."""
    config_exists = CONFIG_PATTERN.search(md_content)
    embedded_config = None
    
    if config_exists:
        # Get the raw content inside the config comment
        embedded_config = config_exists.group(1).strip()
        # Remove the config comment from markdown content
        md_content = CONFIG_PATTERN.sub('', md_content)
    
    return md_content, embedded_config


def inject_config_into_html(html: str, config: str) -> str:
    """Inject embedded config into HTML output."""
    # Insert the raw config content as a script before config.js
    config_script = f'''<script>
{config}
</script>
<script src="config.js">'''
    return html.replace('<script src="config.js">', config_script)

def prepare_html() -> str:
    """Prepare final HTML output."""
    return (BASE_DIR / "index.html").read_text(encoding="utf-8")

# === Route Handlers ===
@app.get("/config.js")
async def serve_config() -> HTMLResponse:
    """Serve the config.js file."""
    config_path = BASE_DIR / "config.js"
    content = config_path.read_text(encoding="utf-8")
    return HTMLResponse(content, media_type="application/javascript")

@app.get("/")
async def index() -> HTMLResponse:
    """Serve the start page from external HTML file."""
    start_page_path = BASE_DIR / "pick_presentation.html"
    content = start_page_path.read_text(encoding="utf-8")
    return HTMLResponse(content)


@app.get("/watch")
async def watch_file(path: str = Query(...)) -> dict[str, str]:
    """Set the file to watch for changes."""
    # Try absolute path first, then relative to current dir
    clean_path = Path(path.strip('"').strip("'"))
    if not clean_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    live_reload_state.file_path = clean_path
    return {"status": "ok"}


@app.get("/markdown")
async def serve_markdown() -> HTMLResponse:
    """Serve the processed markdown content."""
    if not live_reload_state.file_path:
        raise HTTPException(status_code=404, detail="No file selected")
    
    # Load and process markdown
    md_content = load_markdown(live_reload_state.file_path)
    
    # Extract embedded config (remove config block from content)
    md_content, _ = extract_embedded_config(md_content)
    
    return HTMLResponse(md_content, media_type="text/markdown")

@app.get("/view")
async def view_presentation() -> HTMLResponse:
    """Render the presentation view."""
    if not live_reload_state.file_path:
        return HTMLResponse("No file. <a href='/'>Back</a>")
    
    # Load markdown just to extract embedded config
    md_content = load_markdown(live_reload_state.file_path)
    _, embedded_config = extract_embedded_config(md_content)
    
    # Prepare HTML output
    html_output = prepare_html()
    
    # Inject embedded config if present
    if embedded_config:
        html_output = inject_config_into_html(html_output, embedded_config)
    
    return HTMLResponse(html_output)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Handle WebSocket connections for live reload."""
    await websocket.accept()
    try:
        if live_reload_state.file_path:
            async for _ in awatch(live_reload_state.file_path):
                await websocket.send_text("reload")
    except (WebSocketDisconnect, ConnectionError):
        pass  # Client disconnected


if __name__ == "__main__":
    import atexit

    import uvicorn
    
    # Register cleanup for when running directly
    atexit.register(lambda: shutil.rmtree(TEMP_IMAGE_DIR, ignore_errors=True))
    
    uvicorn.run(app, host="127.0.0.1", port=8000)