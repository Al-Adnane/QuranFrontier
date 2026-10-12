#!/usr/bin/env bash
# Start Neo4j and populate the QuranFrontier knowledge graph.
# Usage: ./start_and_populate.sh [--sample 100] [--clear]

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"

echo "=== QuranFrontier Neo4j Knowledge Graph ==="
echo ""

# Parse args
SAMPLE_ARG=""
CLEAR_ARG=""
for arg in "$@"; do
  case $arg in
    --sample) shift; SAMPLE_ARG="--sample $1" ;;
    --sample=*) SAMPLE_ARG="--sample ${arg#*=}" ;;
    --clear) CLEAR_ARG="--clear" ;;
  esac
done

# 1. Check Docker
if ! command -v docker &>/dev/null; then
  echo "❌ Docker not found. Install Docker Desktop: https://www.docker.com"
  exit 1
fi

# 2. Start Neo4j via docker-compose
echo "Starting Neo4j..."
cd "$SCRIPT_DIR"
docker-compose up -d

# 3. Wait for Neo4j to be ready
echo "Waiting for Neo4j to be ready..."
for i in {1..30}; do
  if curl -s http://localhost:7474/ &>/dev/null; then
    echo "✓ Neo4j is ready"
    break
  fi
  sleep 2
  echo "  ... waiting ($i/30)"
done

# 4. Install neo4j Python driver if needed
python3 -c "import neo4j" 2>/dev/null || pip install neo4j --quiet

# 5. Run population script
echo ""
echo "Populating graph..."
cd "$ROOT_DIR"
python3 quran/knowledge-graph/populate_graph.py $SAMPLE_ARG $CLEAR_ARG --verify

echo ""
echo "=== Done ==="
echo "Neo4j Browser: http://localhost:7474"
echo "  Username: neo4j"
echo "  Password: quran-frontier-2026"
echo ""
echo "Example queries:"
echo "  MATCH (v:Verse {key: '2:255'}) RETURN v"
echo "  MATCH (v:Verse)-[:AUTHENTICATED_BY]->(h:Hadith) RETURN v.key, h.grade LIMIT 10"
echo "  MATCH (m:ScienceModule)-[:SUPPORTED_BY]->(h:Hadith) RETURN m.name, h.topic LIMIT 10"
