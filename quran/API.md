# 📡 Quran Folder - API Documentation

**RESTful API for Quranic data access**

---

## Base URL

```
http://localhost:8000/api/v1
```

---

## Authentication

Currently, the API is open for local development. For production:

```bash
# Add API key to headers
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/v1/verses
```

---

## Endpoints

### GET /verses

Get all verses (paginated).

**Query Parameters:**
- `page` (int, default=1): Page number
- `per_page` (int, default=20): Items per page
- `surah` (int, optional): Filter by surah number

**Response:**
```json
{
  "data": [
    {
      "verse_id": "1:1",
      "surah": 1,
      "ayah": 1,
      "text_ar": "بِسْمِ اللَّهِ",
      "text_en": "In the name of Allah",
      "translation_en": "In the name of Allah, the Most Gracious, the Most Merciful"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 6236,
    "total_pages": 312
  }
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/verses?page=1&per_page=10
```

---

### GET /verses/{verse_id}

Get a specific verse by ID.

**Path Parameters:**
- `verse_id` (string): Verse ID in format "surah:ayah"

**Response:**
```json
{
  "verse_id": "1:1",
  "surah": 1,
  "ayah": 1,
  "text_ar": "بِسْمِ اللَّهِ",
  "text_en": "In the name of Allah",
  "translation_en": "In the name of Allah, the Most Gracious, the Most Merciful",
  "concepts": [
    {
      "concept_id": "concept_alpha",
      "confidence": 0.9,
      "tier": 1
    }
  ],
  "themes": ["mercy", "worship"]
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/verses/1:1
```

---

### GET /search

Search verses by semantic similarity.

**Query Parameters:**
- `q` (string, required): Search query (concept name)
- `threshold` (float, default=0.75): Similarity threshold
- `limit` (int, default=10): Maximum results

**Response:**
```json
{
  "query": "mercy",
  "results": [
    {
      "verse_id": "1:1",
      "similarity": 0.89,
      "text_ar": "بِسْمِ اللَّهِ",
      "text_en": "In the name of Allah"
    }
  ]
}
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/search?q=mercy&threshold=0.75&limit=10"
```

---

### GET /concepts

Get all concepts.

**Response:**
```json
{
  "concepts": [
    {
      "concept_id": "concept_alpha",
      "name": "mercy",
      "verse_count": 114,
      "tier": 1
    }
  ]
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/concepts
```

---

### GET /themes

Get all themes.

**Response:**
```json
{
  "themes": [
    {
      "theme_id": "theme_001",
      "name": "mercy",
      "verse_count": 114
    }
  ]
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/themes
```

---

### GET /algorithms/{algorithm_name}

Run an algorithm on demand.

**Path Parameters:**
- `algorithm_name` (string): Algorithm name

**Supported Algorithms:**
- `semantic_field_extractor`
- `narrative_analyzer`
- `morphological_analyzer`
- `jurisprudential_analyzer`

**Query Parameters:**
- `verse_id` (string, optional): Specific verse
- `surah` (int, optional): Specific surah

**Response:**
```json
{
  "algorithm": "semantic_field_extractor",
  "results": {
    "semantic_fields": [
      {
        "name": "Divine Mercy",
        "core_concepts": ["mercy", "compassion"],
        "verse_refs": ["1:1", "1:2", "1:3"]
      }
    ]
  }
}
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/algorithms/semantic_field_extractor?surah=1"
```

---

## Error Handling

All errors return standard HTTP status codes:

| Status Code | Meaning |
|-------------|---------|
| 200 | Success |
| 400 | Bad Request |
| 404 | Not Found |
| 500 | Internal Server Error |

**Error Response Format:**
```json
{
  "error": {
    "code": "VERSE_NOT_FOUND",
    "message": "Verse '999:999' not found",
    "details": {}
  }
}
```

---

## Rate Limiting

For production deployment:

- **Free tier:** 100 requests/minute
- **Standard tier:** 1000 requests/minute
- **Enterprise tier:** Unlimited

---

## SDK Examples

### Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get a verse
response = requests.get(f"{BASE_URL}/verses/1:1")
verse = response.json()
print(verse['text_ar'])

# Search by concept
response = requests.get(f"{BASE_URL}/search", params={"q": "mercy"})
results = response.json()
for result in results['results']:
    print(f"{result['verse_id']}: {result['similarity']:.3f}")
```

### JavaScript

```javascript
const BASE_URL = "http://localhost:8000/api/v1";

// Get a verse
async function getVerse(verseId) {
  const response = await fetch(`${BASE_URL}/verses/${verseId}`);
  const verse = await response.json();
  return verse;
}

// Search by concept
async function searchConcept(concept, limit = 10) {
  const response = await fetch(
    `${BASE_URL}/search?q=${concept}&limit=${limit}`
  );
  const results = await response.json();
  return results;
}
```

---

## Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "database": "connected",
    "neo4j": "connected",
    "redis": "connected"
  }
}
```

---

*API Documentation - March 17, 2026*
