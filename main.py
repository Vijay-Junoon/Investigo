import uvicorn
import os

if __name__ == "__main__":
    # Get port from environment or default to 8000
    port = int(os.getenv("PORT", 8000))
    print(f"Starting AI Research Server on http://localhost:{port} ...")
    uvicorn.run("src.server:app", host="0.0.0.0", port=port, reload=False)
