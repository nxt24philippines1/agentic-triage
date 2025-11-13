# Agentic Triage System - Knowledge Repository Processor

An intelligent system for processing and organizing knowledge repository items using CrewAI, OpenAI, and ChromaDB. The system includes automated document processing, embedding generation, and AI-powered triage agents for metadata extraction and classification.

## Table of Contents

- [Features](#features)
- [Setup](#setup)
- [Usage](#usage)
  - [Phase 1: Process Files](#phase-1-process-files)
  - [Phase 2: Run AI Triage Agent](#phase-2-run-ai-triage-agent)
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
- **Embeddings**: Create embeddings using OpenAI embedding models
- **Vector Storage**: Store and search documents in ChromaDB
- **AI-Powered Triage Agent**: CrewAI agent for analyzing data, extracting metadata, and classifying documents
- **Automated Classification**: Classify documents by type, category, priority, and status
- **Metadata Prediction**: Predict missing metadata fields based on content analysis
- **Structured Output**: Convert unstructured data into structured JSON format

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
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

The system works in two phases:

1. **Phase 1: Process Files** - Process all files in `data/` folder and create embeddings in ChromaDB
2. **Phase 2: Triage Documents** - Use AI agent to analyze, classify, and extract metadata from documents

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

## Configuration

### Embedding Model

Default: `text-embedding-3-small` (OpenAI)

You can change it in `process_data_folder()`:

```python
from main import process_data_folder

results = process_data_folder(
    embedding_model="text-embedding-3-large",  # or "text-embedding-ada-002"
    chunk_size=1500,
    chunk_overlap=300
)
```

Available OpenAI embedding models:
- `text-embedding-3-small` (recommended, cost-effective)
- `text-embedding-3-large` (larger, more capable)
- `text-embedding-ada-002` (older but still supported)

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
- OpenAI API key (for embeddings and agent LLM)
- ChromaDB (embedded, no separate server needed)
- CrewAI (for agent system)
- pypdf, python-docx, python-pptx, pillow (for file processing)

## Quick Start Guide

### Step 1: Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt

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

### OpenAI API
- Embeddings require OpenAI API key
- Agent LLM uses OpenAI GPT-4o-mini (costs apply based on usage)
- OpenAI embeddings are generated via API (costs apply based on usage)
- API calls are made for each document chunk and agent task execution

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

### OpenAI API Errors

If embedding or LLM API calls fail:
- Check API key is set correctly
- Verify API key has sufficient credits
- Check internet connection
- Verify API rate limits and quotas
- Check for API service outages

### ChromaDB Errors

If embedding storage fails:
- Check disk space
- Verify write permissions
- Check ChromaDB version compatibility
- Ensure ChromaDB directory exists and is writable

### Agent Errors

If agent execution fails:
- Ensure ChromaDB has data (run `main.py` first)
- Check OpenAI API key is set correctly
- Verify agent can access ChromaDB (check paths)
- Check LLM API rate limits and quotas

### Import Errors

If you get import errors:
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (3.8+)
- Verify CrewAI is installed: `pip install crewai`
- Check that `main.py` and `agent.py` are in the same directory

## Workflow Example

### Complete Workflow

```bash
# 1. Setup (one-time)
pip install -r requirements.txt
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
