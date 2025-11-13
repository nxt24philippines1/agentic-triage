# Frontend - AI Agent Search Interface

A modern, responsive frontend for the Agentic Triage System, providing an intuitive interface to search and analyze documents using AI-powered triage.

## Features

- 🔍 **Semantic Search**: Search across documents using natural language queries
- 🤖 **AI-Powered Analysis**: Automatic document classification, metadata extraction, and content analysis
- 📊 **Rich Results Display**: Beautiful card-based layout with comprehensive document information
- 🎨 **Modern UI/UX**: Clean, responsive design that works on all devices
- ⚡ **Real-time Processing**: Live status updates and loading indicators
- 🔄 **Error Handling**: Comprehensive error handling with user-friendly messages

## Components

### 1. Streamlit Frontend (`app.py`)

A Python-based web application using Streamlit for the main interface.

**Features:**
- Centered, single-page layout
- Large search input field with query validation
- Number of results selector (1-50)
- Loading spinner during API calls
- Card-based document display with:
  - File information and type badges
  - Classification (type, category, priority, status) with color-coding
  - Metadata (title, author, date, department, source, tags)
  - Content analysis (topics, keywords, entities, summary)
  - Content preview
  - Media information (collapsible)
- Metrics display (total documents, query, search time, version)
- Error handling for API failures, rate limits, and service unavailability

### 2. HTML Reference File (`index.html`)

A single-page HTML application using Tailwind CSS for styling.

**Features:**
- Fully responsive design (mobile, tablet, desktop)
- Tailwind CSS via CDN (no build step required)
- Centered layout with Flexbox
- Large rounded search input
- Prominent "Ask AI" button
- Number of results slider (1-50)
- Card-based results with hover effects
- Collapsible sections for detailed information
- Loading spinner animation
- Error and info message displays
- Keyboard support (Enter key to search)

## Installation

### Prerequisites

- Python 3.8+
- Backend API server running at `http://localhost:8000`

### Setup

1. Install dependencies:

```bash
cd frontend
pip install -r requirements.txt
```

2. Ensure the backend API is running:

```bash
cd ../backend
python api.py
```

The API should be available at `http://localhost:8000`.

## Usage

### Streamlit Frontend

1. Start the Streamlit application:

```bash
cd frontend
streamlit run app.py
```

2. Open your browser to the URL shown (typically `http://localhost:8501`)

3. Enter a search query and click "Ask AI"

4. View results in the card-based display

### HTML Reference File

1. Open `index.html` in a web browser

2. Enter a search query in the input field

3. Adjust the number of results if needed (default: 5)

4. Click "Ask AI" or press Enter

5. View results below

**Note:** The HTML file requires the backend API to be running at `http://localhost:8000`. Due to CORS restrictions, you may need to:
- Use a local web server (e.g., `python -m http.server`)
- Or configure the backend API to allow CORS from your domain

## API Integration

Both frontends connect to the FastAPI backend endpoint:

- **Endpoint**: `POST http://localhost:8000/api/search`
- **Request Body**: 
  ```json
  {
    "query": "your search query",
    "n_results": 5
  }
  ```
- **Response Format**: 
  ```json
  {
    "metadata": {
      "query": "your search query",
      "n_results": 5,
      "timestamp": "2025-01-15T10:30:00.123456",
      "version": "1.0",
      "total_documents": 3
    },
    "documents": [
      {
        "document_id": "...",
        "file_name": "...",
        "file_type": "...",
        "classification": {...},
        "metadata": {...},
        "analysis": {...},
        "media_info": {...},
        "content_preview": "..."
      }
    ]
  }
  ```

## Document Display Features

Each document card displays:

1. **Header**:
   - File name with icon
   - File type badge
   - Priority indicator (color-coded)
   - Status badge

2. **Classification**:
   - Type badge
   - Category badge
   - Status badge (color-coded)
   - Priority level

3. **Metadata**:
   - Title
   - Author
   - Date
   - Department
   - Source
   - Tags (as chips/badges)

4. **Analysis** (collapsible):
   - Topics
   - Keywords (as chips)
   - Summary (highlighted)
   - Entities

5. **Content Preview**:
   - First 500 characters of document content

6. **Media Information** (collapsible):
   - MIME type
   - Format details
   - File size (if available)
   - Encoding information

## Priority Indicators

- 🔴 **Critical**: Red (#dc2626)
- 🟠 **High**: Orange (#ea580c)
- 🟡 **Medium**: Yellow (#ca8a04)
- 🟢 **Low**: Green (#16a34a)

## Status Badges

- 🔵 **New**: Blue (#3b82f6)
- 🟡 **Pending**: Amber (#f59e0b)
- 🟢 **Active**: Green (#10b981)
- 🟣 **Review**: Purple (#8b5cf6)
- 🔴 **Urgent**: Red (#ef4444)
- ⚫ **Resolved**: Gray (#6b7280)

## Error Handling

Both frontends handle the following error scenarios:

- **Connection Errors**: Shows message if API server is not reachable
- **Validation Errors (400)**: Displays specific validation messages
- **Rate Limit Errors (429)**: Shows warning about rate limits
- **Service Unavailable (503)**: Indicates Replicate API issues
- **Timeout Errors**: Shows timeout message for long-running requests
- **Empty Results**: Shows info message when no documents found

## Configuration

### API Endpoint

To change the API endpoint, modify the following:

**Streamlit (`app.py`)**:
```python
API_BASE_URL = "http://localhost:8000"
API_SEARCH_ENDPOINT = f"{API_BASE_URL}/api/search"
```

**HTML (`index.html`)**:
```javascript
const API_BASE_URL = 'http://localhost:8000';
const API_SEARCH_ENDPOINT = `${API_BASE_URL}/api/search`;
```

### Default Number of Results

Both frontends default to 5 results, with a maximum of 50. This can be adjusted in the UI.

## Development

### Streamlit

- Uses Streamlit's native components
- Custom CSS for enhanced styling
- Session state for preserving results
- Sidebar with API status check

### HTML

- Pure HTML/CSS/JavaScript (no build step)
- Tailwind CSS via CDN
- Vanilla JavaScript (no frameworks)
- Responsive design with Tailwind utilities

## Browser Compatibility

The HTML file works in all modern browsers:
- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Troubleshooting

### API Connection Issues

If you see connection errors:
1. Ensure the backend API is running: `cd backend && python api.py`
2. Check the API is accessible at `http://localhost:8000/health`
3. Verify no firewall is blocking the connection

### CORS Issues (HTML)

If the HTML file cannot connect to the API:
1. Use a local web server instead of opening the file directly
2. Or configure CORS in the backend API

### Empty Results

If no documents are found:
1. Ensure documents have been processed: `cd backend && python main.py`
2. Try different search queries
3. Check ChromaDB has data

## License

This project is part of a hackathon submission for N4: Idea Bridge challenge.

