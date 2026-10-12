#!/usr/bin/env python3
"""
Qwen CLI - Main Module
Global command-line interface for Pre-Quranic Mathematical Models
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import dashscope
from dashscope import Generation
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

console = Console()

# Configuration
CONFIG_DIR = Path.home() / '.qwen_cli'
CONFIG_FILE = CONFIG_DIR / 'config.json'

# Find project root (works for both installed and development)
def find_project_root() -> Path:
    """Find project root by looking for metadata directory"""
    # Try current directory first
    current = Path.cwd()
    models_dir = current / 'metadata' / 'mathematical_models'
    if models_dir.exists():
        return current
    
    # Try script location
    script_dir = Path(__file__).parent
    for parent in script_dir.parents:
        models_dir = parent / 'metadata' / 'mathematical_models'
        if models_dir.exists():
            return parent
    
    # Default to known location
    return Path(str(Path(__file__).resolve().parents[4]) + '/corpus/pre-quranic')

PROJECT_ROOT = find_project_root()
DEFAULT_MODELS_DIR = PROJECT_ROOT / 'metadata' / 'mathematical_models'
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / 'output' / 'qwen_cli'


def get_config() -> Dict:
    """Load configuration from file"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'api_key': os.getenv('DASHSCOPE_API_KEY', ''),
        'model': 'qwen-max',
        'timeout': 120,
        'max_tokens': 4096,
        'temperature': 0.1
    }


def save_config(config: Dict):
    """Save configuration to file"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def verify_model(model_name: str, model_data: Dict, config: Dict) -> Dict:
    """Verify a mathematical model using Qwen"""
    dashscope.api_key = config['api_key']
    
    prompt = f"""
You are a mathematics verification expert. Verify this mathematical model from pre-Quranic sacred texts.

Model Data:
{json.dumps(model_data, indent=2, ensure_ascii=False)[:8000]}

Check:
1. All mathematical calculations (formulas, equations)
2. Graph theory representations (nodes, edges, properties)
3. Number theory claims (LCM, GCD, modular arithmetic)
4. Geometric calculations
5. Combinatorial calculations

Respond in JSON format:
{{
    "verified": true/false,
    "confidence": 0.0-1.0,
    "errors": ["list of errors"],
    "corrections": ["list of corrections"],
    "recommendations": ["suggestions"]
}}
"""
    
    try:
        response = Generation.call(
            model=config['model'],
            messages=[{'role': 'user', 'content': prompt}],
            result_format='message',
            temperature=config['temperature'],
            timeout=config['timeout']
        )
        
        if response.status_code == 200:
            content = response.output.choices[0].message.content
            # Try to parse JSON from response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {'verified': False, 'error': 'Could not parse JSON', 'response': content}
            
            result['model_name'] = model_name
            result['timestamp'] = datetime.now().isoformat()
            return result
        else:
            return {
                'model_name': model_name,
                'verified': False,
                'error': f"API Error: {response.code} - {response.message}",
                'timestamp': datetime.now().isoformat()
            }
    
    except Exception as e:
        return {
            'model_name': model_name,
            'verified': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }


def cmd_config(args):
    """Configure API key"""
    config = get_config()
    
    if args.api_key:
        config['api_key'] = args.api_key
        save_config(config)
        console.print("[green]✓[/green] API key configured")
    elif args.show:
        key = config.get('api_key', '')
        if key:
            masked = f"{key[:10]}...{key[-4:]}" if len(key) > 14 else "***"
            console.print(f"API Key: {masked}")
            console.print(f"Model: {config.get('model', 'qwen-max')}")
        else:
            console.print("[yellow]⚠[/yellow] No API key configured")
    else:
        # Interactive configuration
        from getpass import getpass
        api_key = getpass("Enter DashScope API Key: ")
        config['api_key'] = api_key
        
        model = input("Model (qwen-max): ") or 'qwen-max'
        config['model'] = model
        
        save_config(config)
        console.print("[green]✓[/green] Configuration saved")


def cmd_verify(args):
    """Verify mathematical models"""
    config = get_config()
    
    if not config.get('api_key'):
        console.print("[red]✗[/red] API key not configured. Run: qwen-cli config")
        sys.exit(1)
    
    models_dir = DEFAULT_MODELS_DIR
    output_dir = DEFAULT_OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find models to verify
    if args.all:
        model_files = list(models_dir.glob('*_math.json'))
    elif args.model:
        model_files = [models_dir / f"{args.model}.json"]
        if not model_files[0].exists():
            console.print(f"[red]✗[/red] Model not found: {model_files[0]}")
            sys.exit(1)
    else:
        console.print("[red]✗[/red] Specify --all or --model NAME")
        sys.exit(1)
    
    console.print(Panel(f"[blue]Verifying {len(model_files)} model(s)...[/blue]"))
    
    results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Verifying...", total=len(model_files))
        
        for model_file in model_files:
            model_name = model_file.stem
            
            with open(model_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            progress.update(task, description=f"[cyan]Verifying {model_name}...[/cyan]")
            
            result = verify_model(model_name, model_data, config)
            results.append(result)
            
            # Save individual result
            model_output = output_dir / model_name
            model_output.mkdir(exist_ok=True)
            with open(model_output / 'verification.json', 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            progress.advance(task)
    
    # Summary
    verified_count = sum(1 for r in results if r.get('verified', False))
    
    console.print("\n[green]✓[/green] Verification complete!")
    console.print(f"Total: {len(results)} | Verified: {verified_count} | Issues: {len(results) - verified_count}")
    console.print(f"Output: {output_dir}")
    
    # Save summary
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total': len(results),
        'verified': verified_count,
        'results': results
    }
    with open(output_dir / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


def cmd_status(args):
    """Show configuration status"""
    config = get_config()
    
    table = Table(title="Qwen CLI Status")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    # API Key
    api_key = config.get('api_key', '')
    if api_key:
        masked = f"{api_key[:10]}...{api_key[-4:]}" if len(api_key) > 14 else "***"
        table.add_row("API Key", masked)
    else:
        table.add_row("API Key", "[red]Not configured[/red]")
    
    table.add_row("Model", config.get('model', 'qwen-max'))
    table.add_row("Timeout", f"{config.get('timeout', 120)}s")
    table.add_row("Max Tokens", str(config.get('max_tokens', 4096)))
    
    # Count models
    models_dir = DEFAULT_MODELS_DIR
    model_count = len(list(models_dir.glob('*_math.json'))) if models_dir.exists() else 0
    table.add_row("Models Available", str(model_count))
    
    # Config file
    table.add_row("Config File", str(CONFIG_FILE))
    
    console.print(table)


def cmd_list(args):
    """List available mathematical models"""
    models_dir = DEFAULT_MODELS_DIR
    
    if not models_dir.exists():
        console.print("[red]✗[/red] Models directory not found")
        sys.exit(1)
    
    model_files = sorted(models_dir.glob('*_math.json'))
    
    table = Table(title=f"Mathematical Models ({len(model_files)} total)")
    table.add_column("Model Name", style="cyan")
    table.add_column("File", style="green")
    
    for model_file in model_files:
        model_name = model_file.stem
        table.add_row(model_name, model_file.name)
    
    console.print(table)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        prog='qwen-cli',
        description='Qwen CLI - Pre-Quranic Mathematical Models Verification'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Configure API key')
    config_parser.add_argument('--api-key', '-k', help='Set API key')
    config_parser.add_argument('--show', '-s', action='store_true', help='Show current config')
    config_parser.set_defaults(func=cmd_config)
    
    # Verify command
    verify_parser = subparsers.add_parser('verify', help='Verify mathematical models')
    verify_parser.add_argument('--all', '-a', action='store_true', help='Verify all models')
    verify_parser.add_argument('--model', '-m', help='Verify specific model')
    verify_parser.set_defaults(func=cmd_verify)
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show configuration status')
    status_parser.set_defaults(func=cmd_status)
    
    # List command
    list_parser = subparsers.add_parser('list', help='List available models')
    list_parser.set_defaults(func=cmd_list)
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        sys.exit(0)
    
    args.func(args)


if __name__ == '__main__':
    main()
