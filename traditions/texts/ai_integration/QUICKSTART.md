# Quick Start Guide
## AI Integration for Pre-Quranic Mathematical Models

**Time:** 15 minutes  
**Difficulty:** Beginner

---

## Step 1: Install Dependencies (2 min)

```bash
cd /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/ai_integration

# Install Python packages
pip install -r requirements.txt
```

---

## Step 2: Configure API Keys (3 min)

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your API keys
# Get API keys from:
# - GLM: https://open.bigmodel.cn/
# - Kimi: https://kimi.moonshot.cn/
# - MiniMax: https://www.minimaxi.com/
# - Claude: https://console.anthropic.com/
# - GPT-4: https://platform.openai.com/
```

---

## Step 3: Test Connection (2 min)

```bash
# Test all AI providers
python test_connections.py

# Expected output:
# ✓ GLM connected
# ✓ Kimi connected
# ✓ MiniMax connected
# ✓ Claude connected
# ✓ GPT-4 connected
```

---

## Step 4: Run Verification (5 min)

```bash
# Verify all mathematical models
python main_orchestrator.py --verify

# Output will be saved to:
# output/consolidated/final_report.md
```

---

## Step 5: Generate Code (3 min)

```bash
# Generate Python implementations
python main_orchestrator.py --generate-code

# Output will be saved to:
# output/gpt4/code/
# output/minimax/code/
```

---

## Common Commands

### Verify Single Model

```bash
python main_orchestrator.py --verify --model yoruba_ifa
```

### Generate Visualization

```bash
python main_orchestrator.py --generate-viz --model maya_calendar
```

### Cultural Review

```bash
python main_orchestrator.py --cultural-review
```

### Batch Process All

```bash
python main_orchestrator.py --all
```

---

## Viewing Results

```bash
# Open consolidated report
open output/consolidated/final_report.md

# View verification summary
cat output/consolidated/verification_summary.json

# Open generated visualizations
open output/visualizations/
```

---

## Troubleshooting

### API Key Error

```
Error: Invalid API key
Solution: Check .env file, ensure API keys are correct
```

### Rate Limit Error

```
Error: Rate limit exceeded
Solution: Wait 1 minute, or reduce REQUESTS_PER_MINUTE in .env
```

### Connection Timeout

```
Error: Connection timeout
Solution: Check internet connection, try again
```

---

## Next Steps

1. **Review verification report** - Check for mathematical errors
2. **Review cultural feedback** - Ensure sensitivity
3. **Test generated code** - Run Python visualizations
4. **Share results** - Publish findings

---

## Getting Help

- Documentation: `README.md`
- API Guide: `AI_MODEL_INTEGRATION_GUIDE.md`
- Issues: Create GitHub issue
- Email: support@example.com

---

**Status:** READY  
**Version:** 1.0
