#!/usr/bin/env python3
"""
Neo4j Knowledge Graph Setup Script
Purpose: Automate conversion of JSON data to CSV and initialize Neo4j graphs
Created: 2026-03-16
"""

import json
import csv
import os
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KnowledgeGraphSetup:
    """Setup utility for Neo4j Knowledge Graphs"""

    def __init__(self, base_path: str = None):
        """Initialize setup with base path"""
        self.base_path = Path(base_path) if base_path else Path(__file__).parent.parent
        self.import_dir = self.base_path / 'import'
        self.import_dir.mkdir(exist_ok=True)

    def convert_json_to_csv(self, json_file: str, csv_file: str = None,
                           key: str = None) -> str:
        """
        Convert JSON file to CSV format for Neo4j import

        Args:
            json_file: Path to input JSON file
            csv_file: Path to output CSV file (auto-generated if not provided)
            key: JSON key containing array to convert (e.g., 'verses', 'principles')

        Returns:
            Path to created CSV file
        """
        json_path = Path(json_file)
        if not json_path.exists():
            logger.error(f"JSON file not found: {json_file}")
            return None

        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Determine array to convert
            if key and key in data:
                records = data[key]
            elif isinstance(data, list):
                records = data
            else:
                logger.error(f"Cannot find array in JSON. Available keys: {list(data.keys())}")
                return None

            if not records:
                logger.warning(f"No records found in {json_file}")
                return None

            # Determine output path
            if not csv_file:
                csv_file = self.import_dir / (json_path.stem + '.csv')
            else:
                csv_file = Path(csv_file)
                csv_file.parent.mkdir(parents=True, exist_ok=True)

            # Write CSV
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = records[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for record in records:
                    # Flatten nested structures
                    flat_record = self._flatten_record(record)
                    writer.writerow(flat_record)

            logger.info(f"✓ Converted {len(records)} records to {csv_file}")
            return str(csv_file)

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {json_file}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error converting {json_file}: {e}")
            return None

    def _flatten_record(self, record: Dict, parent_key: str = '', sep: str = '_') -> Dict:
        """Flatten nested dictionary for CSV export"""
        items = []
        for k, v in record.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k

            if isinstance(v, dict):
                items.extend(self._flatten_record(v, new_key, sep).items())
            elif isinstance(v, list):
                # Convert lists to comma-separated strings
                items.append((new_key, ','.join(str(item) for item in v)))
            else:
                items.append((new_key, v))

        return dict(items)

    def validate_csv(self, csv_file: str) -> bool:
        """Validate CSV file structure"""
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

                if not rows:
                    logger.warning(f"CSV file is empty: {csv_file}")
                    return False

                logger.info(f"✓ CSV validated: {csv_file} ({len(rows)} rows)")
                return True
        except Exception as e:
            logger.error(f"CSV validation failed: {e}")
            return False

    def setup_quran_data(self, quran_json: str) -> str:
        """Setup normalized Quran data"""
        logger.info("Setting up Quran verse data...")
        csv_path = self.convert_json_to_csv(
            quran_json,
            csv_file=self.import_dir / 'normalized_quran.csv',
            key='verses'
        )

        if csv_path:
            self.validate_csv(csv_path)

        return csv_path

    def setup_principles_data(self, physics_json: str, math_json: str) -> tuple:
        """Setup physics and mathematics principles data"""
        logger.info("Setting up principles data...")

        physics_csv = self.convert_json_to_csv(
            physics_json,
            csv_file=self.import_dir / 'physics_principles.csv',
            key='principles'
        )

        math_csv = self.convert_json_to_csv(
            math_json,
            csv_file=self.import_dir / 'mathematics_principles.csv',
            key='principles'
        )

        if physics_csv:
            self.validate_csv(physics_csv)
        if math_csv:
            self.validate_csv(math_csv)

        return physics_csv, math_csv

    def generate_cypher_batch(self, cypher_file: str, batch_size: int = 1000) -> str:
        """Generate batched Cypher script for large datasets"""
        try:
            with open(cypher_file, 'r') as f:
                content = f.read()

            # Add batch processing comments
            batched = f"""
// Neo4j Cypher Script - Batch Processing Mode
// Batch Size: {batch_size}
// Generated: 2026-03-16

{content}

// Note: Execute in phases as indicated by PHASE comments
// Recommended execution order:
// 1. PHASE 1: Create constraints and indexes
// 2. PHASE 2: Load data (with batch processing)
// 3. PHASE 3+: Build relationships
"""
            return batched
        except Exception as e:
            logger.error(f"Error generating batch Cypher: {e}")
            return None

    def generate_config(self, neo4j_uri: str = "bolt://localhost:7687",
                       neo4j_user: str = "neo4j",
                       neo4j_password: str = "password") -> Dict:
        """Generate configuration dictionary"""
        config = {
            "neo4j": {
                "uri": neo4j_uri,
                "user": neo4j_user,
                "password": neo4j_password,
                "database": "neo4j"
            },
            "import": {
                "batch_size": 1000,
                "encoding": "utf-8"
            },
            "data": {
                "quran_csv": str(self.import_dir / 'normalized_quran.csv'),
                "physics_csv": str(self.import_dir / 'physics_principles.csv'),
                "math_csv": str(self.import_dir / 'mathematics_principles.csv')
            },
            "scripts": {
                "verses": "verse_relationships.cypher",
                "concepts": "concept_graph.cypher"
            }
        }
        return config

    def save_config(self, config: Dict, config_file: str = None) -> str:
        """Save configuration to JSON file"""
        if not config_file:
            config_file = self.base_path / 'knowledge-graph' / 'config.json'
        else:
            config_file = Path(config_file)

        config_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"✓ Configuration saved to {config_file}")
            return str(config_file)
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return None

    def print_summary(self, quran_csv: str = None, physics_csv: str = None,
                     math_csv: str = None) -> None:
        """Print setup summary"""
        print("\n" + "="*70)
        print("NEO4J KNOWLEDGE GRAPH SETUP SUMMARY")
        print("="*70)

        print(f"\nImport Directory: {self.import_dir}")
        print(f"Import Directory Exists: {self.import_dir.exists()}")

        if quran_csv:
            print(f"\n✓ Quran Data: {quran_csv}")
            with open(quran_csv) as f:
                row_count = sum(1 for _ in f) - 1  # Subtract header
                print(f"  Records: {row_count}")

        if physics_csv:
            print(f"\n✓ Physics Principles: {physics_csv}")
            with open(physics_csv) as f:
                row_count = sum(1 for _ in f) - 1
                print(f"  Records: {row_count}")

        if math_csv:
            print(f"\n✓ Mathematics Principles: {math_csv}")
            with open(math_csv) as f:
                row_count = sum(1 for _ in f) - 1
                print(f"  Records: {row_count}")

        print("\n" + "="*70)
        print("NEXT STEPS:")
        print("="*70)
        print("1. Start Neo4j (docker start neo4j)")
        print("2. Copy CSV files to Neo4j import directory")
        print("3. Execute verse_relationships.cypher in Neo4j Browser")
        print("4. Execute concept_graph.cypher in Neo4j Browser")
        print("5. Run query_examples.cypher for validation")
        print("\nDocumentation: README.md")
        print("="*70 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Setup Neo4j Knowledge Graphs for Quranic Analysis'
    )

    parser.add_argument('--quran',
                       default='normalized_quran.json',
                       help='Path to normalized_quran.json')
    parser.add_argument('--physics',
                       default='physics_principles.json',
                       help='Path to physics_principles.json')
    parser.add_argument('--math',
                       default='mathematics_principles.json',
                       help='Path to mathematics_principles.json')
    parser.add_argument('--base-path',
                       default=None,
                       help='Base path for data files')
    parser.add_argument('--neo4j-uri',
                       default='bolt://localhost:7687',
                       help='Neo4j connection URI')
    parser.add_argument('--neo4j-user',
                       default='neo4j',
                       help='Neo4j username')
    parser.add_argument('--neo4j-password',
                       default='password',
                       help='Neo4j password')
    parser.add_argument('--save-config',
                       action='store_true',
                       help='Save configuration to config.json')

    args = parser.parse_args()

    # Initialize setup
    setup = KnowledgeGraphSetup(args.base_path)

    # Convert data files
    quran_csv = setup.setup_quran_data(args.quran)
    physics_csv, math_csv = setup.setup_principles_data(args.physics, args.math)

    # Save configuration if requested
    if args.save_config:
        config = setup.generate_config(
            neo4j_uri=args.neo4j_uri,
            neo4j_user=args.neo4j_user,
            neo4j_password=args.neo4j_password
        )
        setup.save_config(config)

    # Print summary
    setup.print_summary(quran_csv, physics_csv, math_csv)

    return 0 if (quran_csv and physics_csv and math_csv) else 1


if __name__ == '__main__':
    sys.exit(main())
