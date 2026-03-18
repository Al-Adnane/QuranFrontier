# Alibaba Cloud AI Integration
## Pre-Quranic Mathematical Models - DashScope/Qwen Integration

**Version:** 1.0  
**Date:** 2026-03-15  
**Platform:** Alibaba Cloud DashScope API

---

## Overview

This integration uses **Alibaba Cloud DashScope API** to access:
- **Qwen-Max** - Best for complex reasoning
- **Qwen-Plus** - Balanced performance/cost
- **Qwen-Turbo** - Fast, cost-effective
- **Qwen-VL** - Vision-language models
- **Qwen-Audio** - Audio processing

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Alibaba Cloud DashScope API                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Qwen-Max │  │Qwen-Plus │  │Qwen-Turbo│              │
│  └──────────┘  └──────────┘  └──────────┘              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Qwen-VL  │  │  Embed   │  │  TTS     │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                         ▲
                         │
                         │ HTTPS API
                         │
┌─────────────────────────────────────────────────────────┐
│              Local Orchestrator                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  dashscope_provider.py                           │  │
│  │  - QwenMaxProvider                               │  │
│  │  - QwenPlusProvider                              │  │
│  │  - QwenTurboProvider                             │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## Quick Start

### 1. Install Dependencies

```bash
pip install dashscope>=1.14.0
pip install aiohttp pandas numpy networkx plotly
pip install python-dotenv tqdm rich
```

### 2. Get Alibaba Cloud API Key

1. Go to https://dashscope.console.aliyun.com/
2. Sign in/Register
3. Go to API Key Management
4. Create API Key
5. Copy your API key

### 3. Configure

Create `.env` file:
```bash
# Alibaba Cloud DashScope
DASHSCOPE_API_KEY=your_dashscope_api_key_here
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/api/v1

# Model selection
DEFAULT_MODEL=qwen-max
VERIFICATION_MODEL=qwen-max
CODEGEN_MODEL=qwen-max
FAST_MODEL=qwen-turbo
```

### 4. Test Connection

```bash
python test_dashscope.py
```

### 5. Run Verification

```bash
python alibaba_orchestrator.py --verify --models all
```

---

## Provider Implementation

### DashScope Base Provider

```python
# providers/dashscope_provider.py
import dashscope
from dashscope import Generation
from typing import Dict, List, Any, Optional
import json
from pathlib import Path

class DashScopeProvider:
    def __init__(self, api_key: str, model: str = 'qwen-max'):
        dashscope.api_key = api_key
        self.model = model
        self.base_url = "https://dashscope.aliyuncs.com/api/v1"
    
    def chat(self, messages: List[Dict], **kwargs) -> str:
        """
        Send chat request to Qwen model
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            Model response text
        """
        try:
            response = Generation.call(
                model=self.model,
                messages=messages,
                result_format='message',
                **kwargs
            )
            
            if response.status_code == 200:
                return response.output.choices[0].message.content
            else:
                raise Exception(f"API Error: {response.code} - {response.message}")
        
        except Exception as e:
            print(f"DashScope API Error: {e}")
            raise
    
    async def chat_async(self, messages: List[Dict], **kwargs) -> str:
        """Async version of chat"""
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: self.chat(messages, **kwargs))
    
    def verify_math_model(self, model_json: Dict) -> Dict:
        """Verify mathematical model"""
        prompt = f"""
        You are a mathematics verification expert. Please verify this mathematical model 
        extracted from pre-Quranic sacred texts.
        
        Model Data:
        {json.dumps(model_json, indent=2, ensure_ascii=False)}
        
        Please check:
        1. All mathematical calculations (formulas, equations)
        2. Graph theory representations (nodes, edges, properties)
        3. Number theory claims (LCM, GCD, modular arithmetic)
        4. Geometric calculations
        5. Combinatorial calculations
        
        Respond in JSON format:
        {{
            "verified": true/false,
            "confidence": 0.0-1.0,
            "errors": ["list of errors found"],
            "corrections": ["list of corrections"],
            "mathematical_accuracy": "detailed analysis",
            "recommendations": ["suggestions for improvement"]
        }}
        """
        
        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.1)
        
        # Parse JSON response
        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"verified": False, "error": "Could not parse JSON response"}
        except:
            return {"verified": False, "error": "JSON parsing failed", "response": response}
    
    def generate_code(self, specification: str) -> str:
        """Generate Python code"""
        prompt = f"""
        You are an expert Python developer. Generate complete, production-ready code based on this specification:
        
        {specification}
        
        Requirements:
        1. Complete, working code with no placeholders
        2. Comprehensive docstrings
        3. Type hints for all functions
        4. Example usage in __main__
        5. Unit tests using pytest
        6. Error handling
        7. Logging
        
        Format your response in markdown code blocks.
        """
        
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, temperature=0.2)
    
    def create_visualization(self, model_json: Dict, viz_type: str = 'graph') -> str:
        """Generate visualization code"""
        prompt = f"""
        Create interactive {viz_type} visualization for this mathematical model:
        
        {json.dumps(model_json, indent=2)}
        
        Use Plotly for interactive visualization. Include:
        1. Zoom and pan controls
        2. Hover tooltips with detailed information
        3. Legend and labels
        4. Export to PNG/SVG functionality
        5. Responsive design
        
        Provide complete Python code.
        """
        
        return self.generate_code(prompt)
    
    def cultural_review(self, model_json: Dict) -> Dict:
        """Review cultural sensitivity"""
        prompt = f"""
        You are an expert in cultural sensitivity and religious studies. Review this 
        mathematical model of a religious/spiritual tradition.
        
        Model:
        {json.dumps(model_json, indent=2)}
        
        Please assess:
        1. Is this a living tradition? (still actively practiced)
        2. Are there cultural sensitivity concerns?
        3. Is the representation respectful and accurate?
        4. Should community consultation be required?
        5. Are there restricted/sacred elements that shouldn't be published?
        6. What ethical considerations apply?
        
        Respond in JSON:
        {{
            "living_tradition": true/false,
            "sensitivity_level": "low/medium/high",
            "concerns": ["list of concerns"],
            "community_consultation_required": true/false,
            "restrictions": ["any usage restrictions"],
            "recommendations": ["ethical recommendations"]
        }}
        """
        
        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.1)
        
        try:
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return {"error": "Could not parse response", "response": response}
```

### Qwen Model Specific Providers

```python
# providers/qwen_max_provider.py
from .dashscope_provider import DashScopeProvider

class QwenMaxProvider(DashScopeProvider):
    """Qwen-Max: Best for complex reasoning"""
    def __init__(self, api_key: str):
        super().__init__(api_key, model='qwen-max')
        
    def verify_complex_math(self, model_json: Dict) -> Dict:
        """Use Qwen-Max for complex mathematical verification"""
        return self.verify_math_model(model_json)


# providers/qwen_plus_provider.py
from .dashscope_provider import DashScopeProvider

class QwenPlusProvider(DashScopeProvider):
    """Qwen-Plus: Balanced performance/cost"""
    def __init__(self, api_key: str):
        super().__init__(api_key, model='qwen-plus')


# providers/qwen_turbo_provider.py
from .dashscope_provider import DashScopeProvider

class QwenTurboProvider(DashScopeProvider):
    """Qwen-Turbo: Fast, cost-effective"""
    def __init__(self, api_key: str):
        super().__init__(api_key, model='qwen-turbo')
    
    def quick_verify(self, model_json: Dict) -> Dict:
        """Quick verification for initial screening"""
        return self.verify_math_model(model_json)


# providers/qwen_vl_provider.py
from .dashscope_provider import DashScopeProvider
import dashscope
from dashscope import MultiModalConversation

class QwenVLProvider(DashScopeProvider):
    """Qwen-VL: Vision-Language model"""
    def __init__(self, api_key: str):
        super().__init__(api_key, model='qwen-vl-max')
    
    def analyze_diagram(self, image_path: str, question: str) -> str:
        """Analyze mathematical diagrams/images"""
        messages = [{
            'role': 'user',
            'content': [
                {'image': image_path},
                {'text': question}
            ]
        }]
        
        response = MultiModalConversation.call(model=self.model, messages=messages)
        return response.output.choices[0].message.content
```

---

## Main Orchestrator

```python
# alibaba_orchestrator.py
import asyncio
import json
from pathlib import Path
from typing import List, Dict
from providers.dashscope_provider import DashScopeProvider
from providers.qwen_max_provider import QwenMaxProvider
from providers.qwen_plus_provider import QwenPlusProvider
from providers.qwen_turbo_provider import QwenTurboProvider
from utils.loaders import load_mathematical_models
from utils.reporters import generate_consolidated_report
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

class AlibabaCloudOrchestrator:
    def __init__(self):
        api_key = os.getenv('DASHSCOPE_API_KEY')
        if not api_key:
            raise ValueError("DASHSCOPE_API_KEY not found in .env")
        
        self.providers = {
            'qwen-max': QwenMaxProvider(api_key),
            'qwen-plus': QwenPlusProvider(api_key),
            'qwen-turbo': QwenTurboProvider(api_key)
        }
        self.default_provider = self.providers['qwen-max']
        
        self.models_dir = Path('metadata/mathematical_models')
        self.output_dir = Path('output/alibaba_cloud')
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"✅ Alibaba Cloud Orchestrator initialized")
        print(f"   Models: {list(self.providers.keys())}")
        print(f"   Output: {self.output_dir}")
    
    async def verify_all_models(self, model_names: List[str] = None):
        """Verify mathematical models using Qwen models"""
        
        print("\n🔍 Loading mathematical models...")
        models = load_mathematical_models(self.models_dir, model_names)
        print(f"   Loaded {len(models)} models")
        
        results = {}
        
        # Verify with Qwen-Max (best accuracy)
        print("\n🔍 Verifying with Qwen-Max...")
        for model_name, model_data in models.items():
            print(f"   Verifying {model_name}...")
            result = self.providers['qwen-max'].verify_math_model(model_data)
            results[model_name] = result
            
            # Save individual result
            model_output = self.output_dir / model_name
            model_output.mkdir(exist_ok=True)
            with open(model_output / 'qwen_max_verification.json', 'w') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        
        # Cross-verify with Qwen-Plus for consensus
        print("\n🔍 Cross-verifying with Qwen-Plus...")
        for model_name in list(models.keys())[:3]:  # Sample for cross-verification
            print(f"   Cross-verifying {model_name}...")
            result = self.providers['qwen-plus'].verify_math_model(models[model_name])
            results[model_name]['qwen_plus'] = result
        
        # Generate consolidated report
        print("\n📊 Generating consolidated report...")
        report = self.generate_verification_report(results, models)
        
        # Save report
        report_path = self.output_dir / f'verification_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n✅ Verification complete!")
        print(f"   Report: {report_path}")
        
        return results
    
    def generate_verification_report(self, results: Dict, models: Dict) -> str:
        """Generate markdown verification report"""
        report = "# Mathematical Verification Report\n\n"
        report += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "**Platform:** Alibaba Cloud DashScope (Qwen Models)\n\n"
        
        # Summary
        verified_count = sum(1 for r in results.values() if r.get('verified', False))
        total_count = len(results)
        
        report += "## Summary\n\n"
        report += f"- **Total Models:** {total_count}\n"
        report += f"- **Verified:** {verified_count}\n"
        report += f"- **Issues Found:** {total_count - verified_count}\n"
        report += f"- **Success Rate:** {verified_count/total_count*100:.1f}%\n\n"
        
        # Detailed results
        report += "## Detailed Results\n\n"
        for model_name, result in results.items():
            report += f"### {model_name}\n\n"
            report += f"- **Verified:** {'✅' if result.get('verified') else '❌'}\n"
            report += f"- **Confidence:** {result.get('confidence', 0)*100:.1f}%\n"
            
            if result.get('errors'):
                report += f"- **Errors:** {len(result['errors'])}\n"
                for error in result['errors'][:3]:  # Show first 3
                    report += f"  - {error}\n"
            
            if result.get('corrections'):
                report += f"- **Corrections:** {len(result['corrections'])}\n"
            
            report += "\n"
        
        return report
    
    async def generate_all_code(self):
        """Generate code implementations"""
        
        print("\n💻 Generating code with Qwen-Max...")
        models = load_mathematical_models(self.models_dir)
        
        code_results = {}
        
        for model_name, model_data in models.items():
            print(f"   Generating code for {model_name}...")
            
            specification = f"""
            Create Python implementation for {model_name} mathematical model.
            
            Model structure:
            {json.dumps(model_data, indent=2, ensure_ascii=False)[:2000]}  # Truncate for API limits
            
            Include:
            1. Data classes for model structure
            2. Mathematical calculation functions
            3. Visualization with Plotly
            4. Unit tests
            5. Example usage
            """
            
            code = self.providers['qwen-max'].generate_code(specification)
            code_results[model_name] = code
            
            # Save code
            code_output = self.output_dir / 'code' / model_name
            code_output.mkdir(parents=True, exist_ok=True)
            with open(code_output / 'implementation.py', 'w', encoding='utf-8') as f:
                f.write(code)
        
        print(f"\n✅ Code generation complete!")
        print(f"   Output: {self.output_dir / 'code'}")
        
        return code_results
    
    async def cultural_review(self):
        """Review living tradition models"""
        
        print("\n🌍 Conducting cultural review...")
        
        living_traditions = [
            'yoruba_ifa_math',
            'buddhism_abhidharma_math',
            'hinduism_vedic_math',
            'judaism_gematria_math'
        ]
        
        models = load_mathematical_models(self.models_dir, living_traditions)
        
        reviews = {}
        for model_name, model_data in models.items():
            print(f"   Reviewing {model_name}...")
            review = self.providers['qwen-max'].cultural_review(model_data)
            reviews[model_name] = review
        
        # Save reviews
        review_output = self.output_dir / 'cultural_review.json'
        with open(review_output, 'w', encoding='utf-8') as f:
            json.dump(reviews, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Cultural review complete!")
        print(f"   Output: {review_output}")
        
        return reviews

async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Alibaba Cloud AI Integration')
    parser.add_argument('--verify', action='store_true', help='Verify mathematical models')
    parser.add_argument('--generate-code', action='store_true', help='Generate code')
    parser.add_argument('--cultural-review', action='store_true', help='Cultural review')
    parser.add_argument('--models', nargs='+', help='Specific models to process')
    parser.add_argument('--all', action='store_true', help='Run all workflows')
    
    args = parser.parse_args()
    
    orchestrator = AlibabaCloudOrchestrator()
    
    if args.all or args.verify:
        await orchestrator.verify_all_models(args.models)
    
    if args.all or args.generate_code:
        await orchestrator.generate_all_code()
    
    if args.all or args.cultural_review:
        await orchestrator.cultural_review()
    
    print("\n🎉 All workflows complete!")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Usage Examples

### Example 1: Verify Single Model

```python
from providers.qwen_max_provider import QwenMaxProvider
import json

# Initialize provider
provider = QwenMaxProvider(api_key='your_api_key')

# Load model
with open('metadata/mathematical_models/yoruba_ifa_math.json') as f:
    model = json.load(f)

# Verify
result = provider.verify_math_model(model)
print(f"Verified: {result['verified']}")
print(f"Confidence: {result['confidence']}")
```

### Example 2: Batch Verify All

```bash
python alibaba_orchestrator.py --verify --models all
```

### Example 3: Generate Visualization Code

```python
from providers.qwen_max_provider import QwenMaxProvider

provider = QwenMaxProvider(api_key='your_api_key')

# Load model
with open('metadata/mathematical_models/maya_calendar_math.json') as f:
    model = json.load(f)

# Generate visualization code
viz_code = provider.create_visualization(model, 'interactive calendar wheel')

# Save code
with open('output/maya_calendar_viz.py', 'w') as f:
    f.write(viz_code)
```

### Example 4: Cultural Review

```bash
python alibaba_orchestrator.py --cultural-review
```

---

## Cost Optimization

### Model Selection Guide

| Task | Recommended Model | Cost (per 1K tokens) |
|------|------------------|---------------------|
| Complex math verification | Qwen-Max | ~$0.04 |
| Standard verification | Qwen-Plus | ~$0.012 |
| Quick screening | Qwen-Turbo | ~$0.002 |
| Code generation | Qwen-Max | ~$0.04 |
| Cultural review | Qwen-Plus | ~$0.012 |
| Vision analysis | Qwen-VL-Max | ~$0.03 |

### Cost-Saving Tips

```python
# Use Qwen-Turbo for initial screening
turbo = QwenTurboProvider(api_key)
quick_result = turbo.quick_verify(model)

# Only use Qwen-Max for models that pass screening
if quick_result['confidence'] > 0.7:
    max_provider = QwenMaxProvider(api_key)
    final_result = max_provider.verify_math_model(model)
```

---

## API Reference

### DashScope Endpoints

```
Base URL: https://dashscope.aliyuncs.com/api/v1

Text Generation:
  POST /services/aigc/text-generation/generation

Multi-Modal:
  POST /services/aigc/multimodal-generation

Embeddings:
  POST /services/embeddings/text-embedding
```

### Rate Limits

| Model | RPM | TPM |
|-------|-----|-----|
| Qwen-Max | 10 | 10,000 |
| Qwen-Plus | 20 | 20,000 |
| Qwen-Turbo | 50 | 50,000 |

---

## Error Handling

```python
from dashscope import Generation
import dashscope

class RobustDashScopeProvider(DashScopeProvider):
    def chat(self, messages: List[Dict], max_retries: int = 3) -> str:
        for attempt in range(max_retries):
            try:
                response = Generation.call(
                    model=self.model,
                    messages=messages,
                    result_format='message'
                )
                
                if response.status_code == 200:
                    return response.output.choices[0].message.content
                elif response.status_code == 429:
                    # Rate limit, wait and retry
                    import time
                    time.sleep(2 ** attempt)
                else:
                    raise Exception(f"API Error: {response.code}")
            
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                print(f"Retry {attempt + 1}/{max_retries}: {e}")
        
        raise Exception("Max retries exceeded")
```

---

## Monitoring

```python
# Add to provider
from prometheus_client import Counter, Histogram

DASHSCOPE_REQUESTS = Counter(
    'dashscope_requests_total',
    'Total DashScope API requests',
    ['model', 'status']
)

DASHSCOPE_LATENCY = Histogram(
    'dashscope_request_latency',
    'DashScope API latency',
    ['model']
)

class MonitoredProvider(DashScopeProvider):
    def chat(self, messages: List[Dict]) -> str:
        with DASHSCOPE_LATENCY.labels(model=self.model).time():
            try:
                result = super().chat(messages)
                DASHSCOPE_REQUESTS.labels(model=self.model, status='success').inc()
                return result
            except:
                DASHSCOPE_REQUESTS.labels(model=self.model, status='error').inc()
                raise
```

---

## Output Structure

```
output/alibaba_cloud/
├── yoruba_ifa_math/
│   └── qwen_max_verification.json
├── taoist_iching_math/
│   └── qwen_max_verification.json
├── buddhism_abhidharma_math/
│   └── qwen_max_verification.json
├── code/
│   ├── yoruba_ifa_math/
│   │   └── implementation.py
│   └── ...
├── cultural_review.json
└── verification_report_20260315_143022.md
```

---

**Status:** ✅ READY FOR DEPLOYMENT  
**Platform:** Alibaba Cloud DashScope  
**Models:** Qwen-Max, Qwen-Plus, Qwen-Turbo, Qwen-VL  
**Next:** Configure API key and run `python alibaba_orchestrator.py --verify`
