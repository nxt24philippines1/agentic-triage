# ============================================
# FASTAPI APPLICATION
# ============================================
"""
FastAPI REST API for Agentic Triage System

Provides a search endpoint that accepts query parameters and returns
structured triage results matching the triage_results.json format.
"""

from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
import sys

# Import the triage crew execution function
from agent import execute_triage_crew

# Initialize FastAPI app
app = FastAPI(
    title="Agentic Triage API",
    description="REST API for searching and triaging documents using CrewAI",
    version="1.0.0"
)

# ============================================
# REQUEST/RESPONSE MODELS
# ============================================

class SearchRequest(BaseModel):
    """Request model for search endpoint"""
    query: str = Field(..., description="Search query string", min_length=1)
    n_results: int = Field(5, description="Number of results to return", ge=1, le=50)

class DocumentMetadata(BaseModel):
    """Metadata for a single document"""
    query: str
    n_results: int
    timestamp: str
    version: str
    total_documents: int

class SearchResponse(BaseModel):
    """Response model matching triage_results.json format"""
    metadata: DocumentMetadata
    documents: List[Dict[str, Any]]

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    message: str
    query: Optional[str] = None
    n_results: Optional[int] = None
    is_rate_limit: Optional[bool] = False

# ============================================
# API ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Agentic Triage API",
        "version": "1.0.0",
        "description": "REST API for searching and triaging documents using CrewAI",
        "endpoints": {
            "search": "/api/search (POST)",
            "health": "/health (GET)",
            "docs": "/docs (GET)",
            "openapi": "/openapi.json (GET)"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Agentic Triage API"
    }

@app.post("/api/search", response_model=SearchResponse, responses={
    400: {"model": ErrorResponse, "description": "Invalid request parameters"},
    429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
    500: {"model": ErrorResponse, "description": "Internal server error"}
})
async def search_documents(request: SearchRequest = Body(...)):
    """
    Search and triage documents from ChromaDB knowledge base
    
    This endpoint accepts a search query and executes the full triage crew workflow:
    1. Search ChromaDB for relevant documents
    2. Analyze document content
    3. Extract and predict metadata
    4. Classify documents
    5. Identify media types
    6. Convert to structured data
    
    Args:
        request: SearchRequest with query and n_results
    
    Returns:
        SearchResponse matching triage_results.json format with metadata and documents array
    
    Raises:
        HTTPException: 400 for invalid parameters, 429 for rate limits, 500 for execution errors
    """
    try:
        # Validate request
        if not request.query or not request.query.strip():
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid request",
                    "message": "Query parameter is required and cannot be empty",
                    "query": request.query,
                    "n_results": request.n_results
                }
            )
        
        if request.n_results < 1 or request.n_results > 50:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid request",
                    "message": "n_results must be between 1 and 50",
                    "query": request.query,
                    "n_results": request.n_results
                }
            )
        
        # Execute triage crew (don't save to file in API context)
        result = execute_triage_crew(
            query=request.query,
            n_results=request.n_results,
            save_output=False
        )
        
        # Check if execution was successful
        if not result.get("success", False):
            error_msg = result.get("error", "Unknown error occurred")
            is_rate_limit = result.get("is_rate_limit", False)
            is_replicate_error = result.get("is_replicate_error", False)
            
            # Determine status code
            if is_rate_limit:
                status_code = 429
            elif is_replicate_error:
                status_code = 503  # Service Unavailable
            else:
                status_code = 500
            
            raise HTTPException(
                status_code=status_code,
                detail={
                    "error": "Triage execution failed",
                    "message": error_msg,
                    "query": request.query,
                    "n_results": request.n_results,
                    "is_rate_limit": is_rate_limit,
                    "is_replicate_error": is_replicate_error
                }
            )
        
        # Extract documents from result
        documents = []
        result_data = result.get("result", {})
        
        if isinstance(result_data, dict) and "documents" in result_data:
            documents = result_data["documents"]
        elif isinstance(result_data, list):
            documents = result_data
        elif isinstance(result_data, dict):
            # Try to extract documents from nested structure
            if "result" in result_data and "documents" in result_data["result"]:
                documents = result_data["result"]["documents"]
        
        # Format response to match triage_results.json structure
        response = {
            "metadata": {
                "query": request.query,
                "n_results": request.n_results,
                "timestamp": datetime.now().isoformat(),
                "version": "1.0",
                "total_documents": len(documents)
            },
            "documents": documents if documents else []
        }
        
        return response
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Handle unexpected errors
        error_msg = str(e)
        is_rate_limit = (
            "429" in error_msg or
            "rate_limit" in error_msg.lower() or
            "rate limit" in error_msg.lower() or
            "tokens per min" in error_msg.lower()
        )
        is_replicate_error = (
            "ReplicateException" in error_msg or
            "ServiceUnavailableError" in error_msg or
            "No response received from Replicate API" in error_msg or
            "replicate" in error_msg.lower() and "error" in error_msg.lower()
        )
        
        # Determine status code
        if is_rate_limit:
            status_code = 429
        elif is_replicate_error:
            status_code = 503  # Service Unavailable
        else:
            status_code = 500
        
        raise HTTPException(
            status_code=status_code,
            detail={
                "error": "Internal server error",
                "message": error_msg,
                "query": request.query if 'request' in locals() else None,
                "n_results": request.n_results if 'request' in locals() else None,
                "is_rate_limit": is_rate_limit,
                "is_replicate_error": is_replicate_error
            }
        )

# ============================================
# RUN APPLICATION
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    # Get port from command line or use default
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    
    print("=" * 60)
    print("Starting Agentic Triage API")
    print("=" * 60)
    print(f"API will be available at: http://localhost:{port}")
    print(f"Documentation: http://localhost:{port}/docs")
    print(f"Health check: http://localhost:{port}/health")
    print("=" * 60)
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )

