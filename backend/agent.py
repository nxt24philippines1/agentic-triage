# ============================================
# IMPORTS
# ============================================
import os
import json
import re
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

# Import SimpleTriageSystem from main.py
from main import SimpleTriageSystem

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

# Initialize LLM - Prioritize Replicate for CrewAI LLM
# Note: Hugging Face embeddings are used for ChromaDB (no API key required)
replicate_api_key = os.getenv("REPLICATE_API_TOKEN")
openai_api_key = os.getenv("OPENAI_API_KEY")  # Optional fallback for LLM only

if replicate_api_key:
    # Use Replicate as primary LLM for CrewAI
    llm = LLM(
        model="replicate/openai/gpt-4o-mini",
        api_key=replicate_api_key,
        temperature=0.3  # Lower temperature for more consistent data analysis
    )
    print("✓ Replicate LLM initialized successfully! (Primary)")
    print("Model: openai/gpt-4o-mini (via Replicate)")
elif openai_api_key:
    # Fallback to OpenAI only if Replicate is not available
    llm = LLM(
        model="gpt-4o-mini",
        api_key=openai_api_key,
        temperature=0.3
    )
    print("✓ OpenAI LLM initialized successfully! (Fallback)")
    print("Model: gpt-4o-mini")
    print("Note: Consider using REPLICATE_API_TOKEN for LLM to reduce OpenAI usage")
else:
    raise ValueError(
        "No LLM API key found. Please set one of the following in .env file:\n"
        "  - REPLICATE_API_TOKEN (recommended for LLM)\n"
        "  - OPENAI_API_KEY (fallback for LLM)\n"
        "Note: ChromaDB embeddings use Hugging Face (no API key required)."
    )

# ============================================
# TRIAGE AGENT
# ============================================
# Agent: Data Triage Specialist
triage_agent = Agent(
    role='Data Triage Specialist',
    goal='Analyze data, extract and predict metadata, identify media types, and convert unstructured data into structured format',
    backstory="""You are a senior manager and data analysis expert with years of experience in handling complex, 
    unstructured data. You specialize in:
    - Analyzing sparse and incomplete data to extract meaningful insights
    - Understanding context from minimal information
    - Identifying media types and file formats accurately
    - Extracting and predicting metadata from various data sources
    - Converting unstructured data into well-structured, organized formats
    - Classifying documents by type, category, priority, and relevance
    - Detecting patterns and relationships in data that others might miss
    
    Your expertise allows you to quickly assess data quality, determine appropriate categorization, 
    and extract critical information even when data is incomplete or ambiguous. You excel at 
    recognizing file types, understanding document structure, and predicting missing metadata 
    based on content analysis and contextual clues.""",
    llm=llm,
    verbose=True,  # Set to True to see agent reasoning
    allow_delegation=False  # This agent works independently
)

print("✓ Triage Agent created successfully!")
print("  Role: Data Triage Specialist")
print("  Capabilities: Data analysis, metadata extraction, media type detection, unstructured to structured conversion")

# ============================================
# INITIALIZE CHROMADB SYSTEM (Lazy initialization)
# ============================================
# ChromaDB paths - will be initialized when needed
script_dir = Path(__file__).parent
root_dir = script_dir.parent
chroma_db_path = str(root_dir / "chroma_db")
data_dir = str(root_dir / "data")

# ChromaDB system initialization (lazy loading)
# Note: Uses Hugging Face embeddings (no API key required)
_triage_system = None

def get_triage_system() -> SimpleTriageSystem:
    """
    Get or create SimpleTriageSystem instance for ChromaDB access.
    Lazy initialization - only creates when actually needed.
    
    Note: ChromaDB search uses Hugging Face embeddings (all-MiniLM-L6-v2),
    which runs locally and requires no API key.
    """
    global _triage_system
    
    if _triage_system is None:
        print("Initializing ChromaDB system with Hugging Face embeddings...")
        _triage_system = SimpleTriageSystem(
            data_dir=data_dir,
            embedding_model="all-MiniLM-L6-v2",
            chroma_db_path=chroma_db_path,
            collection_name="knowledge_items"
        )
        print("✓ ChromaDB system initialized successfully!")
    
    return _triage_system

print("✓ ChromaDB system will be initialized when needed (lazy loading)")
print("  Note: Uses Hugging Face embeddings (no API key required)")

# ============================================
# CREWAI TOOLS
# ============================================
@tool("search_chromadb_knowledge_base")
def search_chromadb_knowledge_base(query: str, n_results: int = 5) -> str:
    """
    Search the ChromaDB knowledge base for relevant documents based on a query.
    
    Args:
        query: Search query string to find relevant documents
        n_results: Number of results to return (default: 5)
    
    Returns:
        JSON string with search results containing document IDs, metadata, content preview, and similarity scores
    
    Note: Uses Hugging Face embeddings (no API key required).
    """
    try:
        # Lazy initialization - only creates system when actually needed
        system = get_triage_system()
        results = system.search(query, n_results=n_results)
        
        # Format results for agent consumption
        formatted_results = []
        for result in results:
            formatted_results.append({
                "id": result["id"],
                "file_name": result["metadata"].get("file_name", "unknown"),
                "file_path": result["metadata"].get("file_path", "unknown"),
                "file_type": result["metadata"].get("file_type", "unknown"),
                "chunk_index": result["metadata"].get("chunk_index", 0),
                "total_chunks": result["metadata"].get("total_chunks", 1),
                "content_preview": result["document"][:500] if result["document"] else "",
                "similarity_score": 1 - result["distance"] if result["distance"] else 1.0,
                "distance": result["distance"] if result["distance"] else 0.0
            })
        
        return json.dumps(formatted_results, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"Failed to search ChromaDB: {str(e)}"})

print("✓ ChromaDB search tool created successfully!")

# ============================================
# CREWAI TASKS (Task creation functions)
# ============================================

def create_search_knowledge_base_task(query: str, n_results: int = 5) -> Task:
    """Create Task 1: Search ChromaDB"""
    return Task(
        description=f"""Search the ChromaDB knowledge base for documents related to the query: '{query}'.
        
        Use the search_chromadb_knowledge_base tool to find relevant documents.
        Return a list of relevant documents with their file names, types, content previews, and similarity scores.
        Focus on finding the most relevant documents that match the query.
        
        Format your response as a clear list with:
        - Document ID
        - File name
        - File type
        - Content preview (first 200 characters)
        - Similarity score
        
        Query: {query}
        Number of results: {n_results}""",
        agent=triage_agent,
        expected_output="A list of relevant documents from ChromaDB with file names, types, content previews, and similarity scores",
        tools=[search_chromadb_knowledge_base]
    )

def create_analyze_document_content_task(search_task: Task) -> Task:
    """Create Task 2: Analyze Document Content"""
    return Task(
        description="""Analyze the document content retrieved from ChromaDB search results.
        
        For each document in the search results, extract:
        1. Key topics and themes
        2. Important keywords and phrases
        3. Named entities (people, organizations, locations, dates)
        4. Main concepts and ideas
        5. Create a concise summary (2-3 sentences)
        
        Focus on understanding the document's purpose, main points, and key information.
        Provide structured analysis that can be used for further processing.
        
        Use the search results from the previous task to analyze the documents.""",
        agent=triage_agent,
        expected_output="Structured analysis with topics, keywords, entities, concepts, and summaries for each document",
        context=[search_task]
    )

def create_extract_metadata_task(analysis_task: Task) -> Task:
    """Create Task 3: Extract and Predict Metadata"""
    return Task(
        description="""Extract and predict metadata from the analyzed document content.
        
        For each document, extract and predict the following metadata fields:
        1. Title: Extract or predict document title
        2. Author: Extract author name or email if available
        3. Date: Extract creation date or predict if missing
        4. Category: Determine document category (customer-service, product, marketing, security, support, etc.)
        5. Tags: Generate relevant tags (max 5 tags)
        6. Priority: Predict priority level (low, medium, high, critical)
        7. Relevance: Assess relevance score (1-10)
        8. Department: Predict responsible department
        9. Source: Identify data source (internal-suggestion, user-feedback, security-audit, etc.)
        
        Use content analysis and contextual clues to predict missing metadata.
        Base predictions on document content, file type, and extracted information.
        
        Use the document analysis from the previous task.""",
        agent=triage_agent,
        expected_output="JSON structure with extracted and predicted metadata fields for each document",
        context=[analysis_task]
    )

def create_classify_document_task(metadata_task: Task) -> Task:
    """Create Task 4: Classify Documents"""
    return Task(
        description="""Classify documents based on extracted metadata and content analysis.
        
        For each document, classify:
        1. Type: Classify as one of: idea, feature-request, document, issue, query, proposal, image, video, json
        2. Category: Classify as one of: customer-service, product, marketing, security, support, general
        3. Priority: Classify as: low, medium, high, critical
        4. Status: Predict status: new, pending, active, review, urgent, resolved
        
        Use the metadata extracted in the previous task and document content to make accurate classifications.
        Consider document content, file type, and metadata to determine appropriate classifications.
        
        Provide classification results with confidence levels for each classification.""",
        agent=triage_agent,
        expected_output="Classification results with type, category, priority, and status for each document, with confidence levels",
        context=[metadata_task]
    )

def create_identify_media_type_task(metadata_task: Task) -> Task:
    """Create Task 5: Identify Media Type"""
    return Task(
        description="""Identify media type and extract technical metadata from documents.
        
        For each document, identify:
        1. Media type: document, image, video, audio, json, text, etc.
        2. File format: pdf, docx, pptx, png, jpg, mp4, json, etc.
        3. Technical metadata:
           - File size (if available)
           - Dimensions (for images/videos)
           - Format details
           - Encoding information
           - MIME type
        
        Use document metadata from ChromaDB and file type information to identify media types.
        Extract technical metadata from file metadata when available.
        
        Use metadata from the extract_metadata_task.""",
        agent=triage_agent,
        expected_output="Media type identification and technical metadata for each document",
        context=[metadata_task]
    )

def create_convert_to_structured_data_task(
    classify_task: Task,
    media_type_task: Task,
    analysis_task: Task,
    metadata_task: Task
) -> Task:
    """Create Task 6: Convert to Structured Data"""
    return Task(
        description="""Convert unstructured document data into structured JSON format.
        
        Combine all information from previous tasks to create a structured JSON output:
        1. Document ID and file information
        2. Classification results (type, category, priority, status)
        3. Extracted metadata (title, author, date, tags, department, source)
        4. Content analysis (topics, keywords, entities, summary)
        5. Media type and technical metadata
        6. Content preview
        
        Create a consistent schema for all documents:
        - document_id: Unique document identifier
        - file_name: Original file name
        - file_type: File type (pdf, docx, etc.)
        - media_type: Media type (document, image, video, etc.)
        - classification: Type, category, priority, status
        - metadata: Title, author, date, tags, department, source
        - analysis: Topics, keywords, entities, summary
        - media_info: Technical metadata
        - content_preview: First 200 characters of content
        
        Normalize all data formats and ensure consistency.
        Use information from all previous tasks.""",
        agent=triage_agent,
        expected_output="Structured JSON with normalized data for each document, following a consistent schema",
        context=[classify_task, media_type_task, analysis_task, metadata_task]
    )

print("✓ Task creation functions defined successfully!")

# ============================================
# HELPER FUNCTIONS
# ============================================
def format_chromadb_results(results: List[Dict[str, Any]]) -> str:
    """Format ChromaDB search results for agent consumption"""
    formatted = []
    for result in results:
        formatted.append({
            "id": result.get("id", "unknown"),
            "file_name": result.get("metadata", {}).get("file_name", "unknown"),
            "file_type": result.get("metadata", {}).get("file_type", "unknown"),
            "content_preview": result.get("document", "")[:200],
            "similarity": 1 - result.get("distance", 0) if result.get("distance") else 1.0
        })
    return json.dumps(formatted, indent=2, ensure_ascii=False)

def parse_task_output(output: str) -> Dict[str, Any]:
    """
    Parse task output and extract structured data
    
    Handles various formats:
    - Direct JSON string
    - Markdown code blocks with JSON (```json ... ```)
    - Plain text with JSON content
    - Escaped JSON strings
    """
    if not output or not isinstance(output, str):
        return {"error": "Invalid output type"}
    
    # Clean the output
    output = output.strip()
    
    # Remove any escape characters that might be present
    output = output.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"')
    
    # Try to extract JSON from markdown code blocks (most common case)
    # Pattern: ```json ... ``` or ``` ... ```
    json_pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
    json_matches = re.findall(json_pattern, output, re.DOTALL | re.IGNORECASE)
    
    for json_str in json_matches:
        json_str = json_str.strip()
        if json_str:
            try:
                parsed = json.loads(json_str)
                if isinstance(parsed, dict) and len(parsed) > 0:
                    return parsed
            except json.JSONDecodeError as e:
                # Try to fix common issues
                # Remove any trailing commas
                json_str = re.sub(r',\s*}', '}', json_str)
                json_str = re.sub(r',\s*]', ']', json_str)
                try:
                    parsed = json.loads(json_str)
                    if isinstance(parsed, dict) and len(parsed) > 0:
                        return parsed
                except json.JSONDecodeError:
                    continue
    
    # Try to parse as direct JSON
    try:
        if output.startswith("{") or output.startswith("["):
            # Remove any markdown formatting if present
            cleaned = output.strip()
            if cleaned.startswith("```"):
                # Remove markdown code block markers
                cleaned = re.sub(r'^```(?:json)?\s*\n?', '', cleaned)
                cleaned = re.sub(r'\n?```\s*$', '', cleaned)
                cleaned = cleaned.strip()
            
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict) and len(parsed) > 0:
                return parsed
    except json.JSONDecodeError:
        pass
    
    # Try to find the largest JSON object in the text
    # Look for content between { and } that might be JSON
    # Use a more sophisticated pattern to handle nested structures
    brace_count = 0
    start_idx = -1
    json_candidates = []
    
    for i, char in enumerate(output):
        if char == '{':
            if brace_count == 0:
                start_idx = i
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0 and start_idx >= 0:
                json_candidate = output[start_idx:i+1]
                json_candidates.append((len(json_candidate), json_candidate))
                start_idx = -1
    
    # Try to parse the largest candidate first
    json_candidates.sort(reverse=True, key=lambda x: x[0])
    
    for _, json_str in json_candidates:
        try:
            parsed = json.loads(json_str)
            if isinstance(parsed, dict) and len(parsed) > 0:
                # Check if it has meaningful structure
                if "documents" in parsed or "results" in parsed or len(parsed) > 1:
                    return parsed
        except json.JSONDecodeError:
            continue
    
    # If all else fails, return as text but try to format it better
    return {"raw_output": output[:500], "error": "Could not parse JSON from output"}

def save_structured_results(results: Dict[str, Any], output_file: str = "triage_results.json", query: str = "", n_results: int = 0):
    """
    Save structured results to JSON file with metadata
    
    Args:
        results: Parsed results dictionary
        output_file: Output file name
        query: Search query used
        n_results: Number of results requested
    """
    output_path = root_dir / output_file
    
    # Create a structured output with metadata
    structured_output = {
        "metadata": {
            "query": query,
            "n_results": n_results,
            "timestamp": datetime.now().isoformat(),
            "version": "1.0"
        },
        "results": results
    }
    
    # If results already has 'documents' key, use it directly
    if "documents" in results:
        structured_output = {
            "metadata": {
                "query": query,
                "n_results": n_results,
                "timestamp": datetime.now().isoformat(),
                "version": "1.0",
                "total_documents": len(results.get("documents", []))
            },
            "documents": results.get("documents", [])
        }
    elif "output" in results and isinstance(results["output"], str):
        # If output is still a string, try to parse it again
        parsed = parse_task_output(results["output"])
        if "documents" in parsed:
            structured_output = {
                "metadata": {
                    "query": query,
                    "n_results": n_results,
                    "timestamp": datetime.now().isoformat(),
                    "version": "1.0",
                    "total_documents": len(parsed.get("documents", []))
                },
                "documents": parsed.get("documents", [])
            }
        else:
            structured_output["results"] = parsed
    elif isinstance(results, dict) and len(results) > 0:
        # Use results directly but add metadata
        structured_output["results"] = results
    
    # Save with proper formatting
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(structured_output, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Structured results saved to: {output_path}")
    
    # Print summary
    if "documents" in structured_output:
        print(f"  Total documents: {len(structured_output['documents'])}")
    elif "results" in structured_output and isinstance(structured_output["results"], dict):
        if "documents" in structured_output["results"]:
            print(f"  Total documents: {len(structured_output['results']['documents'])}")

print("✓ Helper functions created successfully!")

# ============================================
# CREW ORCHESTRATION
# ============================================
def create_triage_crew(query: str, n_results: int = 5) -> Crew:
    """
    Create a crew with triage agent and all tasks
    
    Args:
        query: Search query for ChromaDB
        n_results: Number of search results to return
    
    Returns:
        Crew instance with triage agent and tasks
    """
    # Use the global agent
    return create_triage_crew_with_agent(query, n_results, triage_agent)

def create_triage_agent_with_llm(llm_instance):
    """
    Create a triage agent with a specific LLM instance
    
    Args:
        llm_instance: LLM instance to use
    
    Returns:
        Agent instance configured with the LLM
    """
    return Agent(
        role='Data Triage Specialist',
        goal='Analyze data, extract and predict metadata, identify media types, and convert unstructured data into structured format',
        backstory="""You are a senior manager and data analysis expert with years of experience in handling complex, 
        unstructured data. You specialize in:
        - Analyzing sparse and incomplete data to extract meaningful insights
        - Understanding context from minimal information
        - Identifying media types and file formats accurately
        - Extracting and predicting metadata from various data sources
        - Converting unstructured data into well-structured, organized formats
        - Classifying documents by type, category, priority, and relevance
        - Detecting patterns and relationships in data that others might miss
        
        Your expertise allows you to quickly assess data quality, determine appropriate categorization, 
        and extract critical information even when data is incomplete or ambiguous. You excel at 
        recognizing file types, understanding document structure, and predicting missing metadata 
        based on content analysis and contextual clues.""",
        llm=llm_instance,
        verbose=True,
        allow_delegation=False
    )

def create_triage_crew_with_agent(query: str, n_results: int, agent_instance):
    """
    Create a crew with a specific agent instance
    
    Args:
        query: Search query for ChromaDB
        n_results: Number of search results to return
        agent_instance: Agent instance to use
    
    Returns:
        Crew instance with the agent and tasks
    """
    # Create tasks dynamically with query and dependencies
    search_task = create_search_knowledge_base_task(query, n_results)
    analysis_task = create_analyze_document_content_task(search_task)
    metadata_task = create_extract_metadata_task(analysis_task)
    classify_task = create_classify_document_task(metadata_task)
    media_type_task = create_identify_media_type_task(metadata_task)
    structured_data_task = create_convert_to_structured_data_task(
        classify_task, media_type_task, analysis_task, metadata_task
    )
    
    # Create crew with specific agent
    crew = Crew(
        agents=[agent_instance],
        tasks=[
            search_task,
            analysis_task,
            metadata_task,
            classify_task,
            media_type_task,
            structured_data_task
        ],
        process=Process.sequential,
        verbose=True
    )
    
    return crew

def execute_triage_crew(query: str, n_results: int = 5, save_output: bool = True) -> Dict[str, Any]:
    """
    Execute the triage crew and process documents
    
    Args:
        query: Search query for ChromaDB
        n_results: Number of search results to return
        save_output: Whether to save results to JSON file
    
    Returns:
        Dictionary with crew execution results
    """
    print("=" * 60)
    print("Starting Triage Crew Execution")
    print("=" * 60)
    print(f"Query: {query}")
    print(f"Number of results: {n_results}")
    print()
    
    # Use the global agent (created with Replicate or OpenAI)
    current_agent = triage_agent
    current_llm = llm
    used_llm_provider = "Replicate" if replicate_api_key else "OpenAI"
    
    # Create crew
    crew = create_triage_crew_with_agent(query, n_results, current_agent)
    
    # Execute crew with retry logic for rate limits and Replicate failures
    max_retries = 3
    retry_delay = 1  # Start with 1 second
    tried_openai_fallback = False
    
    for attempt in range(max_retries):
        try:
            result = crew.kickoff()
            
            # Parse result - handle CrewAI result object
            result_str = str(result)
            if hasattr(result, 'raw') and result.raw:
                result_str = str(result.raw)
            elif hasattr(result, 'output') and result.output:
                result_str = str(result.output)
            
            # Parse the output
            parsed_result = parse_task_output(result_str)
            
            # Extract documents if available
            documents = []
            if "documents" in parsed_result:
                documents = parsed_result["documents"]
            elif "results" in parsed_result and "documents" in parsed_result["results"]:
                documents = parsed_result["results"]["documents"]
            elif isinstance(parsed_result, dict) and "output" in parsed_result:
                # Try to parse the output string again
                nested_parsed = parse_task_output(parsed_result["output"])
                if "documents" in nested_parsed:
                    documents = nested_parsed["documents"]
            
            # Create clean output structure
            clean_output = {
                "documents": documents if documents else parsed_result
            }
            
            # Save results if requested
            if save_output:
                save_structured_results(clean_output, "triage_results.json", query=query, n_results=n_results)
            
            print("=" * 60)
            print("Triage Crew Execution Complete")
            if tried_openai_fallback:
                print(f"Note: Successfully completed with OpenAI fallback after Replicate failure")
            print("=" * 60)
            
            return {
                "success": True,
                "result": clean_output,
                "query": query,
                "n_results": n_results,
                "document_count": len(documents) if documents else 0,
                "llm_provider": "OpenAI (fallback)" if tried_openai_fallback else used_llm_provider
            }
        except Exception as e:
            error_str = str(e)
            error_type = type(e).__name__
            
            # Check if it's a Replicate service error
            is_replicate_error = (
                "ReplicateException" in error_str or
                "ServiceUnavailableError" in error_str or
                "Replicate" in error_type or
                "No response received from Replicate API" in error_str
            )
            
            # Check if it's a rate limit error
            is_rate_limit = (
                "429" in error_str or 
                "rate_limit" in error_str.lower() or
                "rate limit" in error_str.lower() or
                "tokens per min" in error_str.lower()
            )
            
            # If Replicate fails and OpenAI is available, try fallback
            if is_replicate_error and not tried_openai_fallback and openai_api_key:
                print(f"\n⚠ Replicate API error: {error_str[:200]}")
                print(f"   Attempting automatic fallback to OpenAI...")
                print()
                
                # Create new agent with OpenAI
                openai_llm = LLM(
                    model="gpt-4o-mini",
                    api_key=openai_api_key,
                    temperature=0.3
                )
                openai_agent = create_triage_agent_with_llm(openai_llm)
                
                # Create new crew with OpenAI agent
                crew = create_triage_crew_with_agent(query, n_results, openai_agent)
                current_agent = openai_agent
                current_llm = openai_llm
                tried_openai_fallback = True
                used_llm_provider = "OpenAI (fallback)"
                
                print("✓ Switched to OpenAI LLM")
                print("   Model: gpt-4o-mini")
                print()
                
                # Retry immediately with OpenAI
                continue
            
            # Handle rate limit errors
            if is_rate_limit and attempt < max_retries - 1:
                # Extract wait time from error if available
                wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                
                # Try to extract suggested wait time from error message
                wait_match = re.search(r'try again in (\d+)', error_str.lower())
                if wait_match:
                    wait_time = int(wait_match.group(1)) / 1000  # Convert ms to seconds
                    wait_time = max(wait_time, 1)  # At least 1 second
                else:
                    # Use exponential backoff
                    wait_time = retry_delay * (2 ** attempt)
                
                print(f"\n⚠ Rate limit exceeded (attempt {attempt + 1}/{max_retries})")
                print(f"   Waiting {wait_time:.1f} seconds before retry...")
                print(f"   Tip: Consider reducing n_results or processing in smaller batches\n")
                
                time.sleep(wait_time)
                continue
            else:
                # Not a rate limit error, or out of retries
                print(f"\n❌ Error executing crew: {e}")
                
                if is_replicate_error:
                    if openai_api_key:
                        print(f"\n💡 Suggestions:")
                        print(f"   - Replicate API may be experiencing issues")
                        print(f"   - Fallback to OpenAI was attempted but also failed")
                        print(f"   - Wait a few minutes and try again")
                        print(f"   - Check Replicate status: https://status.replicate.com")
                    else:
                        print(f"\n💡 Suggestions:")
                        print(f"   - Replicate API may be experiencing issues")
                        print(f"   - Add OPENAI_API_KEY to .env for automatic fallback")
                        print(f"   - Wait a few minutes and try again")
                        print(f"   - Check Replicate status: https://status.replicate.com")
                elif is_rate_limit:
                    print(f"\n💡 Suggestions:")
                    print(f"   - Wait a few minutes and try again")
                    print(f"   - Reduce n_results (currently: {n_results})")
                    print(f"   - Process documents in smaller batches")
                    print(f"   - Check your API rate limits\n")
                
                return {
                    "success": False,
                    "error": str(e),
                    "query": query,
                    "n_results": n_results,
                    "is_rate_limit": is_rate_limit,
                    "is_replicate_error": is_replicate_error
                }

print("✓ Crew orchestration functions created successfully!")

# ============================================
# MAIN FUNCTION
# ============================================
def main():
    """Main function to execute triage crew"""
    import sys
    
    # Example query
    query = "customer support"
    n_results = 5
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        query = sys.argv[1]
    if len(sys.argv) > 2:
        n_results = int(sys.argv[2])
    
    # Execute crew
    results = execute_triage_crew(query, n_results, save_output=True)
    
    return results

if __name__ == "__main__":
    main()

