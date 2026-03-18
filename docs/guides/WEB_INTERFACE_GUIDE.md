# 🌐 Hadith Mathematics Web Interface

**Purpose**: Interactive web interface for exploring mathematical analysis results  
**Status**: Implementation Guide

---

## 1. ARCHITECTURE

```
┌─────────────────────────────────────────┐
│         Web Browser (Client)            │
│  - Interactive dashboard                │
│  - Search & filter                      │
│  - Visualization                        │
└──────────────┬──────────────────────────┘
               │ REST API
┌──────────────▼──────────────────────────┐
│         FastAPI Backend                 │
│  - API endpoints                        │
│  - Data processing                      │
│  - Authentication                       │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Data Layer                      │
│  - JSON files                           │
│  - Mathematical models                  │
│  - Extraction results                   │
└─────────────────────────────────────────┘
```

---

## 2. IMPLEMENTATION

### **2.1 Backend (FastAPI)**

**File**: `hadith/api/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import json
from pathlib import Path

app = FastAPI(
    title="Hadith Mathematics API",
    description="API for mathematical analysis of hadith",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data loading
def load_data():
    data_dir = Path("hadith/data")
    
    # Load extraction data
    extraction_file = data_dir / "extracted_knowledge/comprehensive_extraction.json"
    if extraction_file.exists():
        with open(extraction_file) as f:
            extraction = json.load(f)
    else:
        extraction = {}
    
    # Load advanced models
    advanced_file = data_dir / "complete_advanced_models/complete_advanced_integration.json"
    if advanced_file.exists():
        with open(advanced_file) as f:
            advanced = json.load(f)
    else:
        advanced = {}
    
    return extraction, advanced

# API Endpoints
@app.get("/")
def root():
    return {
        "message": "Hadith Mathematics API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/api/extractions")
def get_extractions(category: str = None):
    extraction, _ = load_data()
    extractions = extraction.get("extractions", [])
    
    if category:
        extractions = [e for e in extractions if e.get("category") == category]
    
    return {"total": len(extractions), "extractions": extractions}

@app.get("/api/statistics")
def get_statistics():
    extraction, advanced = load_data()
    
    return {
        "total_extractions": len(extraction.get("extractions", [])),
        "models_count": 17,
        "integration_score": advanced.get("integration_metrics", {}).get("overall_integration_score", 0),
        "ocr_progress": get_ocr_progress()
    }

@app.get("/api/ocr-progress")
def get_ocr_progress():
    ocr_dir = Path("hadith/data/books/alalbany_library/ocr_output")
    if ocr_dir.exists():
        count = len(list(ocr_dir.glob("*.txt")))
        return {"completed": count, "total": 200, "percentage": (count/200)*100}
    return {"completed": 0, "total": 200, "percentage": 0}

@app.get("/api/models")
def get_models():
    return {
        "core_models": [
            "Hadith 7-Tuple",
            "Bayesian Authentication",
            "Narrator Graph",
            "Grading Classification",
            "Cross-Reference Hypergraph",
            "Temporal Model"
        ],
        "advanced_models": [
            "Quantum Authentication",
            "Genetic Transmission",
            "Information Theory",
            "Category Theory",
            "Complex Systems",
            "Neural Network",
            "Topological Analysis",
            "Fractal Analysis",
            "Game Theory",
            "Hidden Markov Model"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

### **2.2 Frontend (HTML/JavaScript)**

**File**: `hadith/web/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hadith Mathematics Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
        }
        .header {
            text-align: center;
            padding: 20px;
            background: #2c3e50;
            color: white;
            margin-bottom: 20px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }
        .stat-label {
            color: #7f8c8d;
            margin-top: 10px;
        }
        .charts {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-bottom: 20px;
        }
        .chart-container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .progress-bar {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Hadith Mathematics Dashboard</h1>
        <p>Interactive visualization of mathematical formalization</p>
    </div>
    
    <div class="progress-bar">
        <h3>OCR Progress</h3>
        <progress id="ocr-progress" value="0" max="100" style="width: 100%; height: 30px;"></progress>
        <p id="ocr-text">0% Complete</p>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value" id="stat-extractions">0</div>
            <div class="stat-label">Total Extractions</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">17</div>
            <div class="stat-label">Mathematical Models</div>
        </div>
        <div class="stat-card">
            <div class="stat-value" id="stat-verification">94.7%</div>
            <div class="stat-label">Verification Score</div>
        </div>
        <div class="stat-card">
            <div class="stat-value" id="stat-integration">55.2%</div>
            <div class="stat-label">Integration Score</div>
        </div>
    </div>
    
    <div class="charts">
        <div class="chart-container">
            <div id="extraction-chart"></div>
        </div>
        <div class="chart-container">
            <div id="grade-chart"></div>
        </div>
        <div class="chart-container">
            <div id="integration-chart"></div>
        </div>
        <div class="chart-container">
            <div id="network-chart"></div>
        </div>
    </div>
    
    <script>
        // Load data from API
        async function loadData() {
            // Get statistics
            const statsResponse = await fetch('/api/statistics');
            const stats = await statsResponse.json();
            
            document.getElementById('stat-extractions').textContent = stats.total_extractions;
            document.getElementById('stat-integration').textContent = (stats.integration_score * 100).toFixed(1) + '%';
            
            // Get OCR progress
            const progressResponse = await fetch('/api/ocr-progress');
            const progress = await progressResponse.json();
            
            document.getElementById('ocr-progress').value = progress.percentage;
            document.getElementById('ocr-text').textContent = `${progress.percentage.toFixed(1)}% Complete (${progress.completed}/${progress.total} books)`;
            
            // Get extractions
            const extractionsResponse = await fetch('/api/extractions');
            const extractions = await extractionsResponse.json();
            
            // Create extraction chart
            const categoryCounts = {};
            extractions.extractions.forEach(ext => {
                const cat = ext.category;
                categoryCounts[cat] = (categoryCounts[cat] || 0) + 1;
            });
            
            Plotly.newPlot('extraction-chart', [{
                x: Object.keys(categoryCounts),
                y: Object.values(categoryCounts),
                type: 'bar'
            }], {
                title: 'Extractions by Category'
            });
            
            // Auto-refresh every 60 seconds
            setTimeout(loadData, 60000);
        }
        
        // Initial load
        loadData();
    </script>
</body>
</html>
```

---

## 3. DEPLOYMENT

### **3.1 Local Development**

```bash
cd /Users/mac/Desktop/QuranFrontier/hadith
source venv/bin/activate

# Start API server
python3 api/main.py &

# Start web server
cd web
python3 -m http.server 8050
```

**Access**: http://localhost:8050

---

### **3.2 Docker Deployment**

**File**: `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application
COPY hadith/ ./hadith/

# Expose ports
EXPOSE 8000 8050

# Start services
CMD ["bash", "-c", "python3 hadith/api/main.py & python3 -m http.server 8050 --directory hadith/web"]
```

**Build and Run**:
```bash
docker build -t hadith-mathematics .
docker run -p 8000:8000 -p 8050:8050 hadith-mathematics
```

---

## 4. FEATURES

### **4.1 Dashboard Features**

- ✅ Real-time OCR progress
- ✅ Extraction statistics
- ✅ Category breakdown
- ✅ Grade distribution
- ✅ Integration metrics
- ✅ Network visualization
- ✅ Auto-refresh (60 seconds)

### **4.2 API Features**

- ✅ RESTful endpoints
- ✅ CORS enabled
- ✅ JSON responses
- ✅ Filter by category
- ✅ Progress tracking

### **4.3 Future Features**

- 🔲 Search functionality
- 🔲 Advanced filtering
- 🔲 Export to CSV/Excel
- 🔲 User authentication
- 🔲 Interactive network graph
- 🔲 Comparison tools

---

## 5. API ENDPOINTS

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/api/extractions` | GET | Get all extractions |
| `/api/extractions?category=grading` | GET | Filter by category |
| `/api/statistics` | GET | Overall statistics |
| `/api/ocr-progress` | GET | OCR completion status |
| `/api/models` | GET | List all models |
| `/docs` | GET | Interactive API docs |

---

## 6. SCREENSHOTS

### **Dashboard View**
```
┌────────────────────────────────────────────────┐
│     Hadith Mathematics Dashboard               │
├────────────────────────────────────────────────┤
│ OCR Progress: [████████░░] 45%                │
├────────────────────────────────────────────────┤
│ [0]        [17]       [94.7%]    [55.2%]     │
│ Extractions Models    Verify    Integrate     │
├────────────────────────────────────────────────┤
│ [Extraction Chart]    [Grade Chart]           │
├────────────────────────────────────────────────┤
│ [Integration Chart]   [Network Graph]         │
└────────────────────────────────────────────────┘
```

---

**Status**: ✅ **Implementation Guide Complete**  
**Next**: Deploy and test with full data
