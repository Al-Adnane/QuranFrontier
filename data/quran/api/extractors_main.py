"""
FastAPI application for QuranFrontier extractor endpoints.

This is the main entry point for the extractor query API.
Run with: uvicorn quran.api.extractors_main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from data.quran.api import extractors_router
from data.quran.api import classical_router

# Create FastAPI app
app = FastAPI(
    title="QuranFrontier Extractors API",
    version="1.0.0",
    description=(
        "REST API for running all 20 Quranic corpus extractors on verse text. "
        "Results include source attribution and Ansari scholarly tier validation. "
        "Also serves the five classical text families (naskh, wujuh, amthal, "
        "qisas, fawasil) as citation-grade records, each with its own citation."
    ),
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Add CORS middleware (research API, open for all origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health():
    """Health check — returns 200 when the service is up."""
    return {
        "status": "ok",
        "service": "QuranFrontier Extractors API",
        "version": "1.0.0",
    }


# Include routers
app.include_router(extractors_router.router, prefix="/api/v1")
app.include_router(classical_router.router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
