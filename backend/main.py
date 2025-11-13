"""
Simplified Agentic Triage System
Processes all files in data folder, creates OpenAI embeddings, and stores in ChromaDB
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import mimetypes

# Load environment variables from .env file
from dotenv import load_dotenv

# OpenAI for embeddings
from openai import OpenAI

# ChromaDB for vector storage
import chromadb
from chromadb.config import Settings

# Load .env file - look for it in backend/ and root directory
script_dir = Path(__file__).parent
root_dir = script_dir.parent
env_file_backend = script_dir / ".env"
env_file_root = root_dir / ".env"

# Try to load .env from backend/ first, then root
if env_file_backend.exists():
    load_dotenv(env_file_backend)
elif env_file_root.exists():
    load_dotenv(env_file_root)
else:
    # Try to load .env from current directory as fallback
    load_dotenv()

# File processing libraries
try:
    from pypdf import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document as DocxDocument
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from pptx import Presentation
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

try:
    from PIL import Image
    IMAGE_AVAILABLE = True
except ImportError:
    IMAGE_AVAILABLE = False


class SimpleTriageSystem:
    """Simplified system to process files, create embeddings, and store in ChromaDB"""
    
    def __init__(
        self,
        data_dir: str = "data",
        openai_api_key: Optional[str] = None,
        embedding_model: str = "text-embedding-3-small",
        chroma_db_path: str = "chroma_db",
        collection_name: str = "knowledge_items",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Initialize the system
        
        Args:
            data_dir: Directory containing files to process
            openai_api_key: OpenAI API key (uses OPENAI_API_KEY env var if not provided)
            embedding_model: OpenAI embedding model to use
            chroma_db_path: Path to ChromaDB database
            collection_name: Name of ChromaDB collection
            chunk_size: Size of text chunks in characters (default: 1000)
            chunk_overlap: Overlap between chunks in characters (default: 200)
        """
        self.data_dir = Path(data_dir)
        self.embedding_model = embedding_model
        self.collection_name = collection_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize OpenAI client
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass openai_api_key parameter.")
        
        self.openai_client = OpenAI(api_key=self.openai_api_key)
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=chroma_db_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Knowledge items from data folder"}
        )
    
    def extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        if not PDF_AVAILABLE:
            return f"Error: pypdf not available. Install pypdf: pip install pypdf"
        
        try:
            reader = PdfReader(str(file_path))
            text_parts = []
            for page in reader.pages:
                text_parts.append(page.extract_text())
            return "\n\n".join(text_parts)
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"
    
    def extract_text_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            return f"Error: python-docx not available. Install python-docx: pip install python-docx"
        
        try:
            doc = DocxDocument(str(file_path))
            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            return "\n\n".join(text_parts)
        except Exception as e:
            return f"Error extracting DOCX: {str(e)}"
    
    def extract_text_from_pptx(self, file_path: Path) -> str:
        """Extract text from PPTX file"""
        if not PPTX_AVAILABLE:
            return f"Error: python-pptx not available. Install python-pptx: pip install python-pptx"
        
        try:
            prs = Presentation(str(file_path))
            text_parts = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text_parts.append(shape.text)
            return "\n\n".join(text_parts)
        except Exception as e:
            return f"Error extracting PPTX: {str(e)}"
    
    def extract_metadata_from_image(self, file_path: Path) -> str:
        """Extract metadata from image file"""
        if not IMAGE_AVAILABLE:
            return f"Image file: {file_path.name}"
        
        try:
            with Image.open(file_path) as img:
                metadata = {
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "filename": file_path.name
                }
                return f"Image: {file_path.name}\nFormat: {metadata['format']}\nSize: {metadata['size']}\nMode: {metadata['mode']}"
        except Exception as e:
            return f"Image file: {file_path.name}\nError: {str(e)}"
    
    def load_json_file(self, file_path: Path) -> str:
        """Load and convert JSON file to text"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # Convert JSON to readable text
            if isinstance(data, dict):
                return json.dumps(data, indent=2, ensure_ascii=False)
            elif isinstance(data, list):
                return "\n\n".join([json.dumps(item, indent=2, ensure_ascii=False) for item in data])
            else:
                return str(data)
        except Exception as e:
            return f"Error loading JSON: {str(e)}"
    
    def process_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Process a single file and extract content
        
        Returns:
            Dictionary with file info and content, or None if file cannot be processed
        """
        file_name = file_path.name
        file_suffix = file_path.suffix.lower()
        
        # Determine file type and extract content
        content = ""
        file_type = "unknown"
        
        if file_suffix == ".pdf":
            file_type = "pdf"
            content = self.extract_text_from_pdf(file_path)
        elif file_suffix in [".docx", ".doc"]:
            file_type = "docx"
            content = self.extract_text_from_docx(file_path)
        elif file_suffix in [".pptx", ".ppt"]:
            file_type = "pptx"
            content = self.extract_text_from_pptx(file_path)
        elif file_suffix in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
            file_type = "image"
            content = self.extract_metadata_from_image(file_path)
        elif file_suffix in [".mp4", ".avi", ".mov", ".mkv"]:
            file_type = "video"
            content = f"Video file: {file_name}\nMetadata extraction not implemented"
        elif file_suffix == ".json":
            file_type = "json"
            content = self.load_json_file(file_path)
        else:
            # Skip unknown file types
            return None
        
        # Skip if no content extracted
        if not content or content.strip() == "":
            return None
        
        return {
            "file_name": file_name,
            "file_path": str(file_path),
            "file_type": file_type,
            "content": content
        }
    
    def chunk_text(self, text: str, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None) -> List[str]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (default: self.chunk_size)
            chunk_overlap: Overlap between chunks (default: self.chunk_overlap)
        
        Returns:
            List of text chunks
        """
        if chunk_size is None:
            chunk_size = self.chunk_size
        if chunk_overlap is None:
            chunk_overlap = self.chunk_overlap
        
        if not text or len(text) <= chunk_size:
            return [text] if text else []
        
        chunks = []
        start = 0
        
        while start < len(text):
            # Get chunk
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at word boundary if not at end
            if end < len(text):
                # Look for last space or newline in the last 100 characters
                last_break = max(
                    chunk.rfind('\n\n', -100),  # Paragraph break
                    chunk.rfind('\n', -100),    # Line break
                    chunk.rfind('. ', -100),    # Sentence end
                    chunk.rfind(' ', -50)       # Word break
                )
                if last_break > chunk_size * 0.5:  # Only use break if it's not too early
                    chunk = chunk[:last_break + 1]
                    end = start + last_break + 1
            
            chunks.append(chunk.strip())
            
            # Move start position with overlap
            start = end - chunk_overlap
            if start >= len(text):
                break
        
        return chunks
    
    def create_embedding(self, text: str) -> List[float]:
        """Create embedding for text using OpenAI"""
        if not text or not text.strip():
            text = " "  # Empty string causes issues
        
        # Truncate if too long (OpenAI has a token limit, roughly 8000 tokens = 32000 chars)
        max_chars = 30000
        if len(text) > max_chars:
            text = text[:max_chars]
        
        try:
            response = self.openai_client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error creating embedding: {e}")
            raise
    
    def process_all_files(self) -> Dict[str, Any]:
        """
        Process all files in data directory, create embeddings, and store in ChromaDB
        
        Returns:
            Dictionary with processing results
        """
        if not self.data_dir.exists():
            raise ValueError(f"Data directory does not exist: {self.data_dir}")
        
        # Get all files in data directory
        files = list(self.data_dir.glob("*"))
        files = [f for f in files if f.is_file() and not f.name.startswith(".")]
        
        results = {
            "processed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": []
        }
        
        print(f"Found {len(files)} files in {self.data_dir}")
        print("=" * 60)
        
        for file_path in files:
            print(f"Processing: {file_path.name}...", end=" ")
            
            try:
                # Process file
                file_data = self.process_file(file_path)
                
                if file_data is None:
                    print("SKIPPED (unknown type or no content)")
                    results["skipped"] += 1
                    continue
                
                # Skip chunking for very short content or images/videos
                content = file_data["content"]
                file_type = file_data["file_type"]
                
                # For images and videos, don't chunk (metadata is short)
                if file_type in ["image", "video"] or len(content) <= self.chunk_size:
                    # Create single embedding for small content
                    embedding = self.create_embedding(content)
                    
                    # Prepare metadata
                    metadata = {
                        "file_name": file_data["file_name"],
                        "file_path": file_data["file_path"],
                        "file_type": file_type,
                        "chunk_index": 0,
                        "total_chunks": 1
                    }
                    
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[f"{file_data['file_name']}_chunk_0"],
                        embeddings=[embedding],
                        documents=[content],
                        metadatas=[metadata]
                    )
                    print("✓ SUCCESS (1 chunk)")
                    results["processed"] += 1
                else:
                    # Chunk the content
                    chunks = self.chunk_text(content)
                    num_chunks = len(chunks)
                    
                    if num_chunks == 0:
                        print("SKIPPED (no chunks)")
                        results["skipped"] += 1
                        continue
                    
                    # Create embeddings for all chunks
                    chunk_ids = []
                    chunk_embeddings = []
                    chunk_documents = []
                    chunk_metadatas = []
                    
                    for i, chunk in enumerate(chunks):
                        try:
                            embedding = self.create_embedding(chunk)
                            chunk_ids.append(f"{file_data['file_name']}_chunk_{i}")
                            chunk_embeddings.append(embedding)
                            chunk_documents.append(chunk)
                            chunk_metadatas.append({
                                "file_name": file_data["file_name"],
                                "file_path": file_data["file_path"],
                                "file_type": file_type,
                                "chunk_index": i,
                                "total_chunks": num_chunks
                            })
                        except Exception as e:
                            print(f"\n  Warning: Failed to create embedding for chunk {i}: {e}")
                            continue
                    
                    # Store all chunks in ChromaDB
                    if chunk_ids:
                        self.collection.add(
                            ids=chunk_ids,
                            embeddings=chunk_embeddings,
                            documents=chunk_documents,
                            metadatas=chunk_metadatas
                        )
                        print(f"✓ SUCCESS ({num_chunks} chunks)")
                        results["processed"] += 1
                    else:
                        print("✗ FAILED (no chunks processed)")
                        results["failed"] += 1
                        results["errors"].append(f"Failed to process chunks for {file_path.name}")
                
            except Exception as e:
                error_msg = f"Error processing {file_path.name}: {str(e)}"
                print(f"✗ FAILED: {str(e)}")
                results["failed"] += 1
                results["errors"].append(error_msg)
        
        print("=" * 60)
        print(f"Processing complete!")
        print(f"  Processed: {results['processed']} files")
        print(f"  Failed: {results['failed']} files")
        print(f"  Skipped: {results['skipped']} files")
        
        return results
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents using a query string
        
        Args:
            query: Search query
            n_results: Number of results to return
        
        Returns:
            List of similar documents
        """
        # Create embedding for query
        query_embedding = self.create_embedding(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results["ids"] and len(results["ids"][0]) > 0:
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "document": results["documents"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                })
        
        return formatted_results


def process_data_folder(
    data_dir: Optional[str] = None,
    openai_api_key: Optional[str] = None,
    embedding_model: str = "text-embedding-3-small",
    chroma_db_path: Optional[str] = None,
    collection_name: str = "knowledge_items",
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> Dict[str, Any]:
    """
    Simple function to process all files in data folder
    
    Args:
        data_dir: Path to data folder (default: root/data)
        openai_api_key: OpenAI API key (default: from OPENAI_API_KEY env var)
        embedding_model: OpenAI embedding model (default: text-embedding-3-small)
        chroma_db_path: Path to ChromaDB (default: root/chroma_db)
        collection_name: ChromaDB collection name (default: knowledge_items)
        chunk_size: Size of text chunks in characters (default: 1000)
        chunk_overlap: Overlap between chunks in characters (default: 200)
    
    Returns:
        Dictionary with processing results
    """
    # Determine paths - if running from backend/, go up one level to root
    script_dir = Path(__file__).parent
    root_dir = script_dir.parent
    
    if data_dir is None:
        data_dir = str(root_dir / "data")  # Data folder at root level
    
    if chroma_db_path is None:
        chroma_db_path = str(root_dir / "chroma_db")  # ChromaDB at root level
    
    if openai_api_key is None:
        openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass openai_api_key parameter.")
    
    # Initialize system
    system = SimpleTriageSystem(
        data_dir=data_dir,
        openai_api_key=openai_api_key,
        embedding_model=embedding_model,
        chroma_db_path=chroma_db_path,
        collection_name=collection_name,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    # Process all files
    results = system.process_all_files()
    
    return results


def main():
    """Main function to process all files in data folder"""
    import sys
    
    # Configuration
    # .env file is loaded at module level, so os.getenv will get it from there
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        print("Error: OPENAI_API_KEY not found")
        print("Please set it in one of the following ways:")
        print("1. Create a .env file in backend/ or root directory with: OPENAI_API_KEY=your_api_key")
        print("2. Set environment variable: export OPENAI_API_KEY=your_api_key")
        print("3. Pass it as parameter to process_data_folder()")
        sys.exit(1)
    
    # Process all files
    print("=" * 60)
    print("Simple Triage System - Processing Data Folder")
    print("=" * 60)
    
    results = process_data_folder(
        openai_api_key=openai_api_key,
        embedding_model="text-embedding-3-small"
    )
    
    # Example search
    print("\n" + "=" * 60)
    print("Testing search functionality...")
    
    # Initialize system for search (reuse same config)
    script_dir = Path(__file__).parent
    root_dir = script_dir.parent
    system = SimpleTriageSystem(
        data_dir=str(root_dir / "data"),
        openai_api_key=openai_api_key,
        embedding_model="text-embedding-3-small",
        chroma_db_path=str(root_dir / "chroma_db"),
        collection_name="knowledge_items"
    )
    
    test_query = "customer support"
    search_results = system.search(test_query, n_results=3)
    print(f"Search results for '{test_query}':")
    for i, result in enumerate(search_results, 1):
        print(f"\n{i}. {result['metadata']['file_name']}")
        print(f"   Type: {result['metadata']['file_type']}")
        print(f"   Distance: {result['distance']:.4f}" if result['distance'] else "   Distance: N/A")
        print(f"   Preview: {result['document'][:100]}...")
    
    return results


if __name__ == "__main__":
    main()

