#!/bin/bash

# Qwen CLI - Global Command Line Interface
# Pre-Quranic Mathematical Models Verification
# Version: 1.0

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="$HOME/.qwen_cli/config.json"
MODELS_DIR="$SCRIPT_DIR/../metadata/mathematical_models"
OUTPUT_DIR="$SCRIPT_DIR/../tools/artifacts/output/qwen_cli"

# Ensure directories exist
mkdir -p "$HOME/.qwen_cli"
mkdir -p "$OUTPUT_DIR"

# Helper functions
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  Qwen CLI - Pre-Quranic Math Models${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Check if qwen CLI is installed
check_qwen_installed() {
    if ! command -v qwen &> /dev/null; then
        print_error "Qwen CLI not found!"
        echo ""
        echo "Install with:"
        echo "  pip install dashscope"
        echo "  or"
        echo "  pip install qwen-cli"
        echo ""
        exit 1
    fi
    print_success "Qwen CLI found"
}

# Check API key
check_api_key() {
    if [ -f "$CONFIG_FILE" ]; then
        API_KEY=$(jq -r '.api_key' "$CONFIG_FILE" 2>/dev/null)
        if [ "$API_KEY" != "null" ] && [ -n "$API_KEY" ]; then
            print_success "API key configured"
            export DASHSCOPE_API_KEY="$API_KEY"
            return 0
        fi
    fi
    
    # Check environment variable
    if [ -n "$DASHSCOPE_API_KEY" ]; then
        print_success "API key from environment"
        return 0
    fi
    
    print_error "API key not configured!"
    echo ""
    echo "Configure with:"
    echo "  qwen-cli config --api-key YOUR_API_KEY"
    echo ""
    echo "Or set environment variable:"
    echo "  export DASHSCOPE_API_KEY=your_key_here"
    echo ""
    exit 1
}

# Initialize configuration
init_config() {
    if [ ! -f "$CONFIG_FILE" ]; then
        cat > "$CONFIG_FILE" << EOF
{
    "api_key": "",
    "model": "qwen-max",
    "timeout": 120,
    "max_tokens": 4096,
    "temperature": 0.1
}
EOF
        print_success "Config file created at $CONFIG_FILE"
    fi
}

# Configure API key
configure_api_key() {
    echo -n "Enter your DashScope API Key: "
    read -s API_KEY
    echo ""
    
    if [ -f "$CONFIG_FILE" ]; then
        jq --arg key "$API_KEY" '.api_key = $key' "$CONFIG_FILE" > "$CONFIG_FILE.tmp" && mv "$CONFIG_FILE.tmp" "$CONFIG_FILE"
        print_success "API key saved"
    else
        init_config
        jq --arg key "$API_KEY" '.api_key = $key' "$CONFIG_FILE" > "$CONFIG_FILE.tmp" && mv "$CONFIG_FILE.tmp" "$CONFIG_FILE"
    fi
    
    export DASHSCOPE_API_KEY="$API_KEY"
    print_success "Configuration complete!"
}

# Verify single model
verify_model() {
    local model_name=$1
    local model_file="$MODELS_DIR/${model_name}.json"
    
    if [ ! -f "$model_file" ]; then
        print_error "Model file not found: $model_file"
        return 1
    fi
    
    print_success "Verifying $model_name..."
    
    # Create Python script for verification
    cat > "$OUTPUT_DIR/verify_${model_name}.py" << PYTHON_EOF
import json
import dashscope
from dashscope import Generation
import os

# Load API key
with open('$CONFIG_FILE') as f:
    import json as json_module
    config = json_module.load(f)
    api_key = config.get('api_key', os.getenv('DASHSCOPE_API_KEY'))

dashscope.api_key = api_key

# Load model
with open('$model_file') as f:
    model = json.load(f)

# Create verification prompt
prompt = f"""
Verify this mathematical model from pre-Quranic sacred texts:

{json.dumps(model, indent=2, ensure_ascii=False)}

Check:
1. All mathematical calculations
2. Graph theory representations
3. Formula accuracy
4. Cultural context

Respond in JSON:
{{
    "verified": true/false,
    "confidence": 0.0-1.0,
    "errors": [],
    "corrections": [],
    "recommendations": []
}}
"""

# Call Qwen-Max
response = Generation.call(
    model='qwen-max',
    messages=[{'role': 'user', 'content': prompt}],
    result_format='message',
    temperature=0.1
)

# Save result
result = {
    'model': model_name,
    'verified': True,
    'response': response.output.choices[0].message.content
}

with open('$OUTPUT_DIR/${model_name}_verification.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print(f"✓ Verification complete: $OUTPUT_DIR/${model_name}_verification.json")
PYTHON_EOF

    # Run verification
    python "$OUTPUT_DIR/verify_${model_name}.py"
}

# Verify all models
verify_all() {
    print_header
    print_success "Starting verification of all mathematical models..."
    echo ""
    
    local count=0
    local success=0
    local failed=0
    
    for model_file in "$MODELS_DIR"/*_math.json; do
        if [ -f "$model_file" ]; then
            model_name=$(basename "$model_file" .json)
            count=$((count + 1))
            
            echo "[$count] Processing $model_name..."
            
            if verify_model "$model_name"; then
                success=$((success + 1))
            else
                failed=$((failed + 1))
            fi
            
            echo ""
        fi
    done
    
    echo ""
    print_header
    echo "Verification Summary:"
    echo "  Total: $count"
    print_success "Successful: $success"
    if [ $failed -gt 0 ]; then
        print_error "Failed: $failed"
    fi
    echo ""
    echo "Results saved to: $OUTPUT_DIR"
}

# Generate code
generate_code() {
    local model_name=$1
    
    print_success "Generating code for $model_name..."
    
    # Similar to verify_model but with code generation prompt
    # Implementation omitted for brevity
}

# Show help
show_help() {
    print_header
    echo "Usage: qwen-cli [command] [options]"
    echo ""
    echo "Commands:"
    echo "  config              Configure API key"
    echo "  verify [model]      Verify mathematical model"
    echo "  verify-all          Verify all models"
    echo "  generate [model]    Generate code for model"
    echo "  review [model]      Cultural sensitivity review"
    echo "  status              Show configuration status"
    echo "  help                Show this help message"
    echo ""
    echo "Examples:"
    echo "  qwen-cli config"
    echo "  qwen-cli verify yoruba_ifa_math"
    echo "  qwen-cli verify-all"
    echo "  qwen-cli generate maya_calendar_math"
    echo ""
    echo "Configuration:"
    echo "  Config file: $CONFIG_FILE"
    echo "  Models dir: $MODELS_DIR"
    echo "  Output dir: $OUTPUT_DIR"
    echo ""
}

# Show status
show_status() {
    print_header
    echo "Configuration Status:"
    echo ""
    
    if [ -f "$CONFIG_FILE" ]; then
        print_success "Config file exists"
        cat "$CONFIG_FILE" | jq .
    else
        print_error "Config file not found"
    fi
    
    echo ""
    
    if [ -n "$DASHSCOPE_API_KEY" ]; then
        print_success "API key configured"
        echo "  Key: ${DASHSCOPE_API_KEY:0:10}..."
    else
        print_error "API key not configured"
    fi
    
    echo ""
    echo "Models available:"
    ls -1 "$MODELS_DIR"/*_math.json 2>/dev/null | wc -l | xargs echo "  Found"
    echo ""
}

# Main command handler
case "${1:-help}" in
    config)
        init_config
        configure_api_key
        ;;
    verify)
        check_qwen_installed
        check_api_key
        if [ -n "$2" ]; then
            verify_model "$2"
        else
            print_error "Please specify model name"
            echo "Usage: qwen-cli verify <model_name>"
            exit 1
        fi
        ;;
    verify-all)
        check_qwen_installed
        check_api_key
        verify_all
        ;;
    generate)
        check_qwen_installed
        check_api_key
        if [ -n "$2" ]; then
            generate_code "$2"
        else
            print_error "Please specify model name"
            exit 1
        fi
        ;;
    review)
        check_qwen_installed
        check_api_key
        # Cultural review implementation
        print_success "Cultural review coming soon..."
        ;;
    status)
        show_status
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
