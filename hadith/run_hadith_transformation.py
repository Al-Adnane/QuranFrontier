"""
Hadith Mathematical Transformation - Main Runner

Complete pipeline for downloading, transforming, and serving
mathematical hadith data.

Usage:
    python run_hadith_transformation.py --download --transform --serve

Author: QuranFrontier Team
Date: March 16, 2026
"""

import argparse
import sys
import json
from pathlib import Path
import logging
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from hadith_math.transformer import HadithMathematicalTransformer
from hadith_math.authentication import HadithGrader, create_authentication_report
from hadith_math.isnad_analysis import IsnadGraphAnalyzer, create_graph_report

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_download(output_dir: str = "hadith/data"):
    """Download hadith collections"""
    logger.info("=" * 60)
    logger.info("STEP 1: Downloading Hadith Collections")
    logger.info("=" * 60)
    
    from scripts.download_hadith import HadithDownloader, download_sample_data
    
    # Download sample data (for immediate use)
    sample_data = download_sample_data()
    
    # Try to download from external sources
    try:
        downloader = HadithDownloader(output_dir=output_dir)
        results = downloader.download_synchronous()
        
        logger.info(f"\nDownload Summary:")
        for source, data in results.items():
            count = len(data) if isinstance(data, dict) else 1
            logger.info(f"  {source}: {count} collections")
        
    except Exception as e:
        logger.warning(f"External download failed: {e}")
        logger.info("Using sample data only")
    
    return sample_data


def run_transform(input_dir: str, output_dir: str):
    """Transform hadith data to mathematical format"""
    logger.info("=" * 60)
    logger.info("STEP 2: Mathematical Transformation")
    logger.info("=" * 60)
    
    # Initialize transformer
    transformer = HadithMathematicalTransformer()
    
    # Load all hadith data
    all_hadiths = []
    input_path = Path(input_dir)
    
    # Load from JSON files
    for json_file in input_path.glob("*.json"):
        if "sample" in json_file.name or "mathematical" in json_file.name:
            logger.info(f"Loading {json_file.name}...")
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_hadiths.extend(data)
                else:
                    all_hadiths.append(data)
    
    if not all_hadiths:
        logger.error("No hadith data found to transform!")
        return
    
    logger.info(f"\nTotal hadiths to transform: {len(all_hadiths)}")
    
    # Transform
    transformer.transform_collection(all_hadiths)
    
    # Build narrator graph
    transformer.build_narrator_graph(all_hadiths)
    
    # Build cross-references
    transformer.build_quran_cross_reference()
    
    # Analyze isnad graph
    analyzer = IsnadGraphAnalyzer(transformer.narrator_graph)
    
    # Get key narrators
    key_narrators = analyzer.identify_key_narrators(10)
    logger.info("\nTop 10 Key Narrators:")
    for name, metrics in key_narrators:
        logger.info(f"  {name}: influence={metrics.influence_score:.3f}")
    
    # Export
    transformer.export_mathematical_representation(output_dir)
    
    # Print statistics
    stats = transformer.get_statistics()
    logger.info("\n" + "=" * 60)
    logger.info("Transformation Statistics")
    logger.info("=" * 60)
    for key, value in stats.items():
        if isinstance(value, dict):
            logger.info(f"{key}:")
            for k, v in value.items():
                logger.info(f"  {k}: {v}")
        else:
            logger.info(f"{key}: {value}")
    
    return transformer


def run_authentication_analysis(output_dir: str):
    """Run authentication analysis on transformed hadiths"""
    logger.info("=" * 60)
    logger.info("STEP 3: Authentication Analysis")
    logger.info("=" * 60)
    
    # Load transformed data
    mathematical_file = Path(output_dir) / "hadith_mathematical.json"
    if not mathematical_file.exists():
        logger.error("No transformed data found! Run transformation first.")
        return
    
    with open(mathematical_file, 'r', encoding='utf-8') as f:
        hadiths = json.load(f)
    
    # Initialize grader
    grader = HadithGrader()
    
    # Analyze sample hadiths
    reports = []
    for hadith in hadiths[:10]:  # First 10 as sample
        try:
            grade, confidence = grader.grade_hadith(
                collection=hadith['collection'],
                chain_strength=hadith['isnad']['strength_score'],
                chains=[(
                    [n['name'] for n in hadith['isnad']['narrators']],
                    hadith['isnad']['strength_score']
                )],
                matn_text=hadith['matn']['arabic']
            )
            
            report = create_authentication_report(
                hadith_id=hadith['id'],
                grade=grade,
                confidence=confidence,
                chain_strength=hadith['isnad']['strength_score'],
                corroboration_count=1,
                textual_score=1.0
            )
            
            reports.append(report)
            
        except Exception as e:
            logger.warning(f"Error analyzing {hadith['id']}: {e}")
    
    # Save reports
    reports_file = Path(output_dir) / "authentication_reports.json"
    with open(reports_file, 'w', encoding='utf-8') as f:
        json.dump(reports, f, indent=2)
    
    logger.info(f"✓ Generated {len(reports)} authentication reports")
    
    return reports


def run_graph_analysis(output_dir: str):
    """Run comprehensive graph analysis"""
    logger.info("=" * 60)
    logger.info("STEP 4: Graph Analysis")
    logger.info("=" * 60)
    
    import networkx as nx
    
    # Load graph
    graph_file = Path(output_dir) / "narrator_graph.graphml"
    if not graph_file.exists():
        logger.error("No graph data found! Run transformation first.")
        return
    
    graph = nx.read_graphml(graph_file)
    
    # Analyze
    analyzer = IsnadGraphAnalyzer(graph)
    
    # Create report
    report = create_graph_report(analyzer)
    
    # Save report
    report_file = Path(output_dir) / "graph_analysis_report.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    
    logger.info(f"✓ Graph analysis saved to {report_file}")
    
    return report


def run_server(host: str = "0.0.0.0", port: int = 8000):
    """Start the API server"""
    logger.info("=" * 60)
    logger.info("STEP 5: Starting API Server")
    logger.info("=" * 60)
    
    import uvicorn
    from hadith_math.api import app
    
    logger.info(f"Starting server at http://{host}:{port}")
    logger.info("API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(app, host=host, port=port)


def main():
    parser = argparse.ArgumentParser(
        description="Hadith Mathematical Transformation Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Run complete pipeline
    python run_hadith_transformation.py --all
    
    # Download only
    python run_hadith_transformation.py --download
    
    # Transform only
    python run_hadith_transformation.py --transform
    
    # Start API server
    python run_hadith_transformation.py --serve --host 0.0.0.0 --port 8000
        """
    )
    
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download hadith collections"
    )
    parser.add_argument(
        "--transform",
        action="store_true",
        help="Transform to mathematical format"
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Run authentication and graph analysis"
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start API server"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run complete pipeline (download + transform + analyze)"
    )
    parser.add_argument(
        "--input-dir",
        default="hadith/data",
        help="Input directory for hadith data"
    )
    parser.add_argument(
        "--output-dir",
        default="hadith/data/mathematical",
        help="Output directory for transformed data"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Server host"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Server port"
    )
    
    args = parser.parse_args()
    
    # If no arguments, show help
    if not any([args.download, args.transform, args.analyze, args.serve, args.all]):
        parser.print_help()
        return
    
    # Run pipeline
    if args.all or args.download:
        run_download(args.input_dir)
    
    if args.all or args.transform:
        run_transform(args.input_dir, args.output_dir)
    
    if args.all or args.analyze:
        run_authentication_analysis(args.output_dir)
        run_graph_analysis(args.output_dir)
    
    if args.serve:
        run_server(args.host, args.port)


if __name__ == "__main__":
    main()
