# Agentic Triage System - Knowledge Repository Processor

An intelligent system for processing and organizing knowledge repository items using CrewAI, OpenAI, and ChromaDB. The system includes automated document processing, embedding generation, and AI-powered triage agents for metadata extraction and classification.

## Table of Contents

- [Features](#features)
- [Setup](#setup)
- [Usage](#usage)
  - [Phase 1: Process Files](#phase-1-process-files)
  - [Phase 2: Run AI Triage Agent](#phase-2-run-ai-triage-agent)
  - [Phase 3: REST API (Optional)](#phase-3-rest-api-optional)
- [File Types Supported](#file-types-supported)
- [AI Triage Agent System](#ai-triage-agent-system)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Requirements](#requirements)
- [Quick Start Guide](#quick-start-guide)
- [Troubleshooting](#troubleshooting)
- [Workflow Example](#workflow-example)
- [Project Structure](#project-structure)

## Features

- **Multi-format Support**: Process PDF, DOCX, PPTX, images (JPG, PNG, etc.), videos (MP4, AVI, etc.), and JSON files
- **Content Extraction**: Extract text from documents and metadata from images/videos
- **Text Chunking**: Intelligent text chunking with overlap for better embeddings
- **Embeddings**: Create embeddings using Hugging Face sentence-transformers models
- **Vector Storage**: Store and search documents in ChromaDB
- **AI-Powered Triage Agent**: CrewAI agent for analyzing data, extracting metadata, and classifying documents
- **Automated Classification**: Classify documents by type, category, priority, and status
- **Metadata Prediction**: Predict missing metadata fields based on content analysis
- **Structured Output**: Convert unstructured data into structured JSON format
- **REST API**: FastAPI-based REST API for document search and triage with interactive documentation

## Setup

### 1. Install Dependencies

```bash
pip install --no-warn-script-location -r requirements.txt
```

**Note:** The `--no-warn-script-location` flag suppresses warnings about scripts not being on PATH. To suppress these warnings globally, you can create a pip configuration file:
- **On Windows:** Create `%APPDATA%\pip\pip.ini` with:
  ```ini
  [global]
  no-warn-script-location = true
  ```
- **On Linux/Mac:** Create `~/.pip/pip.conf` with:
  ```ini
  [global]
  no-warn-script-location = true
  ```

### 2. Set Environment Variables

Create a `.env` file in either the `backend` directory or root directory:

**Option A: Create in backend directory**
```bash
cd backend
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

**Option B: Create in root directory**
```bash
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

The system will automatically find the `.env` file in either location.

**Or set it in your environment:**
```bash
export OPENAI_API_KEY=your_openai_api_key_here
```

**Note:** The `.env` file format should be:
```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

Make sure there are no spaces around the `=` sign.

### 3. Prepare Data Directory

Create a `data` directory at the root level and place your files there:

```bash
mkdir -p data
```

### 4. Prepare Your Data

Place your files in the `data/` directory at the root level. The system supports:
- PDF files (`.pdf`)
- Word documents (`.docx`)
- PowerPoint presentations (`.pptx`)
- Images (`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`)
- Videos (`.mp4`, `.avi`, `.mov`, `.mkv`)
- JSON files (`.json`)

You can organize files in subdirectories within `data/` if needed. The system will process all files it recognizes.

**Example structure:**
```
data/
├── sample.pdf
├── report.docx
├── presentation.pptx
├── image.png
├── video.mp4
└── data.json
```

## Usage

### Overview

The system works in three phases:

1. **Phase 1: Process Files** - Process all files in `data/` folder and create embeddings in ChromaDB
2. **Phase 2: Triage Documents** - Use AI agent to analyze, classify, and extract metadata from documents
3. **Phase 3: REST API (Optional)** - Expose search and triage functionality via REST API

### Phase 1: Process Files

#### Option A: Command Line

Process all files in the data folder and create embeddings:

```bash
cd backend
python main.py
```

This will:
- Process all files in the `data/` directory
- Extract content from documents
- Chunk text for large documents
- Create embeddings using OpenAI
- Store embeddings and metadata in ChromaDB

#### Option B: Programmatic Usage

```python
from main import process_data_folder, SimpleTriageSystem

# Process all files in data folder
results = process_data_folder(
    data_dir="data",
    openai_api_key="your-api-key",  # or use env var
    embedding_model="text-embedding-3-small",
    chunk_size=1000,
    chunk_overlap=200
)

# View results
print(f"Processed: {results['processed']} files")
print(f"Failed: {results['failed']} files")
print(f"Skipped: {results['skipped']} files")

# Or use SimpleTriageSystem directly
system = SimpleTriageSystem(
    data_dir="data",
    openai_api_key="your-api-key",
    chunk_size=1500,
    chunk_overlap=300
)
results = system.process_all_files()

# Search ChromaDB
search_results = system.search("customer support", n_results=5)
```

### Phase 2: Run AI Triage Agent

After processing files, run the AI triage agent to analyze and classify documents.

#### Option A: Command Line

```bash
cd backend
python agent.py
```

Or with custom query:

```bash
python agent.py "customer support" 5
```

The agent will:
- Search ChromaDB for relevant documents
- Analyze document content
- Extract and predict metadata
- Classify documents
- Generate structured JSON output

Results are saved to `triage_results.json` at the root level.

#### Option B: Programmatic Usage

```python
from agent import execute_triage_crew

# Execute triage crew with custom query
results = execute_triage_crew(
    query="security vulnerability",
    n_results=5,
    save_output=True
)

# Access results
if results["success"]:
    print(f"Processed {len(results['result'])} documents")
    print(results["result"])
else:
    print(f"Error: {results['error']}")
```

### Phase 3: REST API (Optional)

The system includes a FastAPI REST API for searching and triaging documents.

#### Starting the API Server

```bash
cd backend
python api.py
```

Or specify a custom port:

```bash
python api.py 8080
```

The API will be available at:
- API: `http://localhost:8000`
- Interactive Documentation: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`
- OpenAPI Schema: `http://localhost:8000/openapi.json`

#### API Endpoints

##### 1. GET `/` - Root Endpoint

Returns API information and available endpoints.

**Example Request:**
```bash
curl http://localhost:8000/
```

**Example Response:**
```json
{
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
```

##### 2. GET `/health` - Health Check

Returns API health status.

**Example Request:**
```bash
curl http://localhost:8000/health
```

**Example Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.123456",
  "service": "Agentic Triage API"
}
```

##### 3. POST `/api/search` - Search and Triage Documents

Searches ChromaDB and executes the full triage workflow.

**Request Body:**
```json
{
  "query": "customer support",
  "n_results": 5
}
```

**Parameters:**
- `query` (string, required): Search query string (min length: 1)
- `n_results` (integer, optional): Number of results to return (default: 5, min: 1, max: 50)

**Example Request (cURL):**
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "customer support",
    "n_results": 5
  }'
```

**Example Request (Python):**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/search",
    json={
        "query": "customer support",
        "n_results": 5
    }
)

if response.status_code == 200:
    result = response.json()
    print(f"Found {result['metadata']['total_documents']} documents")
    for doc in result['documents']:
        print(f"- {doc.get('file_name', 'Unknown')}")
else:
    print(f"Error: {response.status_code}")
    print(response.json())
```

**Example Response:**
```json
{
  "metadata": {
    "query": "customer support",
    "n_results": 5,
    "timestamp": "2024-01-15T10:30:00.123456",
    "version": "1.0",
    "total_documents": 3
  },
  "documents": [
    {
      "document_id": "support_ticket_chunk_0",
      "file_name": "support_ticket.pdf",
      "file_type": "pdf",
      "media_type": "document",
      "classification": {
        "type": "support-ticket",
        "category": "customer-service",
        "priority": "high",
        "status": "new"
      },
      "metadata": {
        "title": "Customer Support Request",
        "author": "customer@example.com",
        "date": "2024-01-15",
        "tags": ["support", "customer"],
        "department": "customer-support",
        "source": "user-query"
      },
      "analysis": {
        "topics": ["customer support", "technical issue"],
        "keywords": ["support", "issue", "help"],
        "entities": ["Customer Support Team"],
        "summary": "Customer requesting assistance with technical issue"
      },
      "media_info": {
        "format": "pdf",
        "mime_type": "application/pdf"
      },
      "content_preview": "I need help with..."
    }
  ]
}
```

**Error Responses:**

**400 Bad Request** (Invalid parameters):
```json
{
  "error": "Invalid request",
  "message": "Query parameter is required and cannot be empty",
  "query": "",
  "n_results": 5
}
```

**429 Too Many Requests** (Rate limit exceeded):
```json
{
  "error": "Triage execution failed",
  "message": "Rate limit reached for gpt-4o-mini",
  "query": "customer support",
  "n_results": 5,
  "is_rate_limit": true
}
```

**500 Internal Server Error**:
```json
{
  "error": "Internal server error",
  "message": "Error details here",
  "query": "customer support",
  "n_results": 5,
  "is_rate_limit": false
}
```

#### Using the API

**Python Example:**
```python
import requests
from typing import Dict, Any

def search_documents(query: str, n_results: int = 5) -> Dict[str, Any]:
    """Search and triage documents via API"""
    response = requests.post(
        "http://localhost:8000/api/search",
        json={"query": query, "n_results": n_results}
    )
    response.raise_for_status()
    return response.json()

# Usage
results = search_documents("security vulnerability", 10)
for doc in results["documents"]:
    print(f"File: {doc['file_name']}")
    print(f"Category: {doc['classification']['category']}")
    print(f"Priority: {doc['classification']['priority']}")
    print()
```

**JavaScript/Node.js Example:**
```javascript
async function searchDocuments(query, nResults = 5) {
  const response = await fetch('http://localhost:8000/api/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, n_results: nResults })
  });
  
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  
  return await response.json();
}

// Usage
const results = await searchDocuments('customer support', 5);
console.log(`Found ${results.metadata.total_documents} documents`);
results.documents.forEach(doc => {
  console.log(`- ${doc.file_name}: ${doc.classification.category}`);
});
```

## File Types Supported

- **PDF**: Text extraction using pypdf
- **DOCX**: Text extraction using python-docx
- **PPTX**: Text extraction using python-pptx
- **Images**: Metadata extraction (JPG, PNG, GIF, BMP)
- **Videos**: Metadata extraction (MP4, AVI, MOV, MKV)
- **JSON**: Load and convert JSON files to text

## AI Triage Agent System

### Agent: Data Triage Specialist

The triage agent is a CrewAI agent that specializes in:
- Analyzing complex, unstructured data
- Extracting and predicting metadata
- Identifying media types and file formats
- Classifying documents by type, category, priority, and status
- Converting unstructured data into structured formats

### Tasks Workflow

The agent executes 6 sequential tasks:

1. **Search ChromaDB**: Search for relevant documents based on a query
2. **Analyze Document Content**: Extract topics, keywords, entities, and create summaries
3. **Extract Metadata**: Extract and predict metadata fields (title, author, date, category, tags, priority, etc.)
4. **Classify Documents**: Classify documents by type, category, priority, and status
5. **Identify Media Type**: Identify media types and extract technical metadata
6. **Convert to Structured Data**: Convert all information into structured JSON format

### Tool: ChromaDB Search

The agent uses a custom tool `search_chromadb_knowledge_base` that:
- Searches ChromaDB for relevant documents
- Returns formatted results with metadata, content previews, and similarity scores
- Integrates with the `SimpleTriageSystem` from `main.py`

### Output Format

The agent generates structured JSON with the following schema:

```json
{
  "document_id": "filename_chunk_0",
  "file_name": "document.pdf",
  "file_type": "pdf",
  "media_type": "document",
  "classification": {
    "type": "idea",
    "category": "customer-service",
    "priority": "high",
    "status": "new"
  },
  "metadata": {
    "title": "Extracted title",
    "author": "author@example.com",
    "date": "2024-01-15",
    "tags": ["tag1", "tag2"],
    "department": "customer-support",
    "source": "internal-suggestion"
  },
  "analysis": {
    "topics": ["topic1", "topic2"],
    "keywords": ["keyword1", "keyword2"],
    "entities": ["entity1", "entity2"],
    "summary": "Document summary"
  },
  "media_info": {
    "format": "pdf",
    "mime_type": "application/pdf"
  },
  "content_preview": "First 200 characters..."
}
```

## Architecture

### Modules

1. **main.py**: Main pipeline that processes files, creates embeddings, and stores in ChromaDB
   - `SimpleTriageSystem`: Core class for file processing and ChromaDB management
   - `process_data_folder()`: Function to process all files in data folder
   - Supports chunking, embedding generation, and vector storage

2. **agent.py**: CrewAI agent system for intelligent document triage
   - `triage_agent`: Data Triage Specialist agent
   - `search_chromadb_knowledge_base`: Tool for searching ChromaDB
   - 6 sequential tasks for document analysis and classification
   - Crew orchestration for task execution

3. **api.py**: FastAPI REST API for document search and triage
   - `POST /api/search`: Search and triage documents endpoint
   - `GET /health`: Health check endpoint
   - `GET /`: Root endpoint with API information
   - Interactive documentation at `/docs`

### Data Flow

#### Phase 1: Document Processing (main.py)
1. Load files from `data/` directory
2. Extract content based on file type (PDF, DOCX, PPTX, images, videos, JSON)
3. Chunk text content (for large documents)
4. Create embeddings using OpenAI
5. Store embeddings and metadata in ChromaDB

#### Phase 2: Document Triage (agent.py)
1. Search ChromaDB for relevant documents
2. Analyze document content (topics, keywords, entities, summaries)
3. Extract and predict metadata (title, author, date, category, tags, priority, etc.)
4. Classify documents (type, category, priority, status)
5. Identify media types and technical metadata
6. Convert to structured JSON format

#### Phase 3: REST API (api.py - Optional)
1. Start FastAPI server
2. Accept HTTP POST requests to `/api/search`
3. Execute triage crew workflow
4. Return structured JSON response
5. Support health checks and interactive documentation

## Configuration

### Embedding Model

Default: `all-MiniLM-L6-v2` (Hugging Face)

You can change it in `process_data_folder()`:

```python
from main import SimpleTriageSystem

system = SimpleTriageSystem(
    embedding_model="all-mpnet-base-v2",  # or other sentence-transformers models
    chunk_size=1500,
    chunk_overlap=300
)
```

Available Hugging Face embedding models (sentence-transformers):
- `all-MiniLM-L6-v2` (default, fast and efficient, 384 dimensions)
- `all-mpnet-base-v2` (higher quality, 768 dimensions)
- `sentence-transformers/all-MiniLM-L12-v2` (larger, more accurate)
- See [sentence-transformers models](https://www.sbert.net/docs/pretrained_models.html) for more options

**Note**: Embeddings run locally using Hugging Face sentence-transformers (no API key required).

### Text Chunking

Default: `chunk_size=1000`, `chunk_overlap=200`

You can customize chunking parameters:

```python
from main import SimpleTriageSystem

system = SimpleTriageSystem(
    chunk_size=1500,      # Larger chunks
    chunk_overlap=300     # More overlap
)
```

### ChromaDB Storage

Default location: `chroma_db` (at root level)

You can change it in `process_data_folder()`:

```python
results = process_data_folder(
    chroma_db_path="custom/path/to/chroma_db",
    collection_name="custom_collection"
)
```

### LLM Configuration

The agent uses OpenAI GPT-4o-mini by default. You can configure it in `agent.py`:

- **Model**: `gpt-4o-mini` (default) or `gpt-4o` for better accuracy
- **Temperature**: `0.3` (default) for consistent analysis
- **Fallback**: Supports Replicate if OpenAI key is not available

## Sample Data

The system processes any files placed in the `data/` directory. You can:

1. **Add your own files**: Simply place PDF, DOCX, PPTX, images, videos, or JSON files in the `data/` directory
2. **Organize in subdirectories**: Create subdirectories within `data/` to organize files
3. **Process JSON files**: JSON files will be loaded and converted to text for processing

The system automatically:
- Detects file types based on extensions
- Extracts content from documents
- Extracts metadata from images and videos
- Processes all supported file types

## Requirements

- Python 3.8+
- OpenAI API key or Replicate API token (for LLM)
- ChromaDB (embedded, no separate server needed)
- CrewAI (for agent system)
- FastAPI and uvicorn (for REST API)
- pypdf, python-docx, python-pptx, pillow (for file processing)
- sentence-transformers (for Hugging Face embeddings)

## Quick Start Guide

### Step 1: Setup Environment

```bash
# Install dependencies
pip install --no-warn-script-location -r requirements.txt

# Create .env file with OpenAI API key
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

### Step 2: Prepare Data

```bash
# Create data directory (if not exists)
mkdir -p data

# Place your files in the data/ directory
# Supported formats: PDF, DOCX, PPTX, images (JPG, PNG, etc.), videos (MP4, etc.), JSON
```

### Step 3: Process Files

```bash
# Process all files in data folder and create embeddings
python main.py
```

This will:
- Process all files in `data/` directory
- Extract content and chunk text
- Create embeddings
- Store in ChromaDB

### Step 4: Run Triage Agent

```bash
# Run agent with default query
python agent.py

# Or with custom query
python agent.py "customer support" 5
```

This will:
- Search ChromaDB for relevant documents
- Analyze and classify documents
- Generate structured JSON output
- Save results to `triage_results.json`

### Step 5: Start REST API (Optional)

```bash
# Start API server (default port 8000)
python api.py

# Or specify custom port
python api.py 8080
```

This will:
- Start FastAPI server at `http://localhost:8000`
- Provide REST API for document search and triage
- Interactive documentation at `http://localhost:8000/docs`

**Example API call:**
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "customer support", "n_results": 5}'
```

## Important Notes

### File Processing
- Files should be placed in the `data/` directory (at root level)
- The system processes all supported file types automatically
- Images and videos get metadata extraction; text documents get full content extraction
- JSON files are loaded and converted to text for processing
- Text chunking improves embedding quality for large documents (chunks with overlap)
- File processing is automatic - just place files in the `data/` directory

### ChromaDB
- Embeddings are stored locally in ChromaDB
- ChromaDB collection is automatically created if it doesn't exist
- Default location: `chroma_db/` at root level
- Collection name: `knowledge_items` (configurable)

### Embeddings
- Embeddings use Hugging Face sentence-transformers (no API key required)
- Embeddings run locally on your machine
- Default model: `all-MiniLM-L6-v2` (384 dimensions, fast and efficient)
- Models are downloaded automatically on first use (~80MB)

### LLM API
- Agent LLM uses Replicate (primary) or OpenAI (fallback)
- Set `REPLICATE_API_TOKEN` in `.env` for Replicate LLM (recommended)
- Set `OPENAI_API_KEY` in `.env` for OpenAI LLM (fallback)
- API calls are made for each agent task execution
- Costs apply based on usage (Replicate or OpenAI)

### Agent System
- Agent results are saved to `triage_results.json` at root level
- Agent executes 6 sequential tasks
- Ensure ChromaDB has data before running the agent (run `main.py` first)
- Agent uses ChromaDB search to find relevant documents

### Workflow
1. Place files in `data/` directory
2. Run `main.py` to process files and create embeddings
3. Run `agent.py` to analyze and classify documents
4. View results in `triage_results.json`

## Troubleshooting

### Missing Files

If files are not found, check:
- Files exist in the `data/` directory (at root level)
- File extensions are correct (`.pdf`, `.docx`, `.pptx`, `.jpg`, `.png`, `.mp4`, `.json`, etc.)
- File permissions allow reading
- Files are not corrupted or empty

**Tip**: Place sample files in the `data/` directory to test the system:
```bash
# Create data directory
mkdir -p data

# Add your test files (PDF, DOCX, PPTX, images, videos, JSON)
# Then run:
cd backend
python main.py
```

**Note**: The system processes all files it recognizes in the `data/` directory. Ensure files have valid extensions.

### LLM API Errors

If LLM API calls fail:
- Check API key is set correctly (`REPLICATE_API_TOKEN` or `OPENAI_API_KEY`)
- Verify API key has sufficient credits/quota
- Check internet connection
- Verify API rate limits and quotas
- Check for API service outages
- Use Replicate as primary (recommended) to reduce rate limit issues

### Embedding Errors

If embedding creation fails:
- Check disk space (models are cached locally)
- Verify internet connection (for model download)
- Check sentence-transformers installation
- Try a different embedding model if needed

### ChromaDB Errors

If embedding storage fails:
- Check disk space
- Verify write permissions
- Check ChromaDB version compatibility
- Ensure ChromaDB directory exists and is writable

### Agent Errors

If agent execution fails:
- Ensure ChromaDB has data (run `main.py` first)
- Check LLM API key is set correctly (`REPLICATE_API_TOKEN` or `OPENAI_API_KEY`)
- Verify agent can access ChromaDB (check paths)
- Check LLM API rate limits and quotas
- Use Replicate as primary to reduce rate limit issues

### API Errors

If REST API fails:
- Ensure API server is running (`python api.py`)
- Check ChromaDB has data (run `main.py` first)
- Verify LLM API keys are set correctly
- Check API server logs for detailed error messages
- Ensure port is not already in use (default: 8000)

### Import Errors

If you get import errors:
- Ensure all dependencies are installed: `pip install --no-warn-script-location -r requirements.txt`
- Check Python version (3.8+)
- Verify CrewAI is installed: `pip install crewai`
- Check that `main.py` and `agent.py` are in the same directory

## Workflow Example

### Complete Workflow

```bash
# 1. Setup (one-time)
pip install --no-warn-script-location -r requirements.txt
echo "OPENAI_API_KEY=your_api_key" > .env

# 2. Prepare data
mkdir -p data
# Place your files in the data/ directory
cd backend

# 3. Process files and create embeddings
python main.py

# 4. Run triage agent
python agent.py "customer support" 5

# 5. View results
cat ../triage_results.json
```

### Programmatic Usage

```python
# Process files
from main import process_data_folder

results = process_data_folder(
    openai_api_key="your-api-key",
    chunk_size=1000,
    chunk_overlap=200
)

# Run agent
from agent import execute_triage_crew

agent_results = execute_triage_crew(
    query="security vulnerability",
    n_results=5,
    save_output=True
)

# Access results
if agent_results["success"]:
    print(agent_results["result"])
```

## Project Structure

```
nxt24/
├── backend/
│   ├── main.py              # File processing and ChromaDB integration
│   ├── agent.py             # CrewAI agent system
│   ├── api.py               # FastAPI REST API
│   ├── requirements.txt     # Python dependencies
│   ├── README.md           # This file
│   └── .env                # Environment variables (create this)
├── data/                   # Input files directory
│   ├── sample.pdf
│   ├── sample_list.json
│   └── ...
├── chroma_db/              # ChromaDB storage (auto-created)
│   └── ...
└── triage_results.json     # Agent output (auto-generated)
```

## License

This project is part of a hackathon submission for N4: Idea Bridge challenge.
