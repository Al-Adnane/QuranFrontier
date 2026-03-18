# Qwen CLI - Command Line Interface
## Pre-Quranic Mathematical Models Verification

**Platform:** Alibaba Cloud DashScope (Qwen)  
**Version:** 1.0  
**Installation:** Global CLI Tool

---

## 🔑 API Key Expiration - Solution

### Why Keys Expire Fast:

| Issue | Cause | Solution |
|-------|-------|----------|
| **30-day expiry** | Free trial keys | Upgrade to paid account |
| **Quota exceeded** | Monthly limits | Increase quota or buy more |
| **Security rotation** | Auto-rotation | Use RAM Role instead |
| **Inactive keys** | 90-day inactivity | Use key regularly |

### Get Long-Term API Key:

**Option 1: Paid Account (Recommended)**
```
1. Go to https://dashscope.console.aliyun.com/
2. Upgrade to paid account
3. Create API Key
4. Keys don't expire (but have quota limits)
```

**Option 2: RAM Role (Enterprise)**
```
1. Create RAM Role in Alibaba Cloud Console
2. Attach DashScope permissions
3. Use STS tokens (1-hour expiry but auto-renewable)
```

**Option 3: Multiple Keys (Fallback)**
```
Store multiple keys in config:
{
  "api_keys": [
    "key_1",
    "key_2",
    "key_3"
  ],
  "current_key_index": 0
}
```

---

## Installation

### Step 1: Install Dependencies

```bash
# Install dashscope SDK
pip install dashscope>=1.14.0

# Make CLI executable
chmod +x qwen-cli.sh

# Add to PATH (optional)
echo 'export PATH="$PATH:/Users/mac/Desktop/QuranFrontier/corpus/pre-quranic"' >> ~/.bashrc
source ~/.bashrc
```

### Step 2: Configure API Key

```bash
# Run configuration
./qwen-cli.sh config

# Or set environment variable (persistent)
echo 'export DASHSCOPE_API_KEY=your_key_here' >> ~/.bashrc
source ~/.bashrc

# Or set temporarily
export DASHSCOPE_API_KEY=your_key_here
```

### Step 3: Test Installation

```bash
# Check status
./qwen-cli.sh status

# Expected output:
# ✓ Qwen CLI found
# ✓ API key configured
# ✓ Config file exists
#   Found 13 models
```

---

## Usage

### Verify Single Model

```bash
./qwen-cli.sh verify yoruba_ifa_math
```

### Verify All Models

```bash
./qwen-cli.sh verify-all
```

### Generate Code

```bash
./qwen-cli.sh generate maya_calendar_math
```

### Cultural Review

```bash
./qwen-cli.sh review buddhism_abhidharma_math
```

### Check Status

```bash
./qwen-cli.sh status
```

### Show Help

```bash
./qwen-cli.sh help
```

---

## Output Structure

```
output/qwen_cli/
├── yoruba_ifa_math_verification.json
├── taoist_iching_math_verification.json
├── buddhism_abhidharma_math_verification.json
├── verify_yoruba_ifa_math.py
├── verify_taoist_iching_math.py
└── verification_summary.json
```

---

## Configuration File

Location: `~/.qwen_cli/config.json`

```json
{
    "api_key": "sk-xxxxxxxxxxxxxxxx",
    "model": "qwen-max",
    "timeout": 120,
    "max_tokens": 4096,
    "temperature": 0.1,
    "retry_attempts": 3,
    "quota_warning_threshold": 0.8
}
```

---

## Environment Variables

```bash
# Required
export DASHSCOPE_API_KEY=your_api_key

# Optional
export DASHSCOPE_MODEL=qwen-max
export DASHSCOPE_TIMEOUT=120
export DASHSCOPE_MAX_TOKENS=4096
```

---

## Troubleshooting

### API Key Expired

```bash
# Get new key from console
# https://dashscope.console.aliyun.com/apiKey

# Update config
./qwen-cli.sh config
```

### Quota Exceeded

```bash
# Check quota
# https://dashscope.console.aliyun.com/quota

# Options:
# 1. Wait for next month
# 2. Purchase more quota
# 3. Use qwen-turbo (cheaper)
```

### Connection Timeout

```bash
# Increase timeout in config
jq '.timeout = 300' ~/.qwen_cli/config.json > ~/.qwen_cli/config.json.tmp
mv ~/.qwen_cli/config.json.tmp ~/.qwen_cli/config.json
```

### Model Not Found

```bash
# Check available models
# https://help.aliyun.com/zh/dashscope/developer-reference/model-list

# Update config with valid model
jq '.model = "qwen-plus"' ~/.qwen_cli/config.json > ~/.qwen_cli/config.json.tmp
mv ~/.qwen_cli/config.json.tmp ~/.qwen_cli/config.json
```

---

## Advanced Usage

### Use Different Models

```bash
# Edit config for specific model
jq '.model = "qwen-turbo"' ~/.qwen_cli/config.json > ~/.qwen_cli/config.json.tmp
mv ~/.qwen_cli/config.json.tmp ~/.qwen_cli/config.json

# Verify with turbo (faster, cheaper)
./qwen-cli.sh verify-all
```

### Batch Processing

```bash
# Verify specific models only
for model in yoruba_ifa_math maya_calendar_math hinduism_vedic_math; do
    ./qwen-cli.sh verify $model
done
```

### Custom Output Directory

```bash
export QWEN_OUTPUT_DIR=/path/to/custom/output
./qwen-cli.sh verify-all
```

---

## Integration with Python

```python
# Use in Python scripts
import subprocess
import json

# Run verification
result = subprocess.run(
    ['./qwen-cli.sh', 'verify', 'yoruba_ifa_math'],
    capture_output=True,
    text=True
)

# Load results
with open('output/qwen_cli/yoruba_ifa_math_verification.json') as f:
    verification = json.load(f)
```

---

## Cost Management

### Monitor Usage

```bash
# Check current quota
curl -X GET \
  https://dashscope.aliyuncs.com/api/v1/quota \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### Estimate Costs

| Model | Cost per 1K tokens | 13 Models (est.) |
|-------|-------------------|------------------|
| qwen-max | $0.04 | ~$50-80 |
| qwen-plus | $0.012 | ~$15-25 |
| qwen-turbo | $0.002 | ~$3-5 |

### Reduce Costs

```bash
# Use turbo for initial screening
jq '.model = "qwen-turbo"' ~/.qwen_cli/config.json > tmp.json
mv tmp.json ~/.qwen_cli/config.json
./qwen-cli.sh verify-all

# Then use max for important models only
jq '.model = "qwen-max"' ~/.qwen_cli/config.json > tmp.json
mv tmp.json ~/.qwen_cli/config.json
./qwen-cli.sh verify yoruba_ifa_math
```

---

## Automation

### Cron Job (Daily Verification)

```bash
# Edit crontab
crontab -e

# Add daily verification at 2 AM
0 2 * * * /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/qwen-cli.sh verify-all >> /var/log/qwen_cli.log 2>&1
```

### GitHub Actions

```yaml
# .github/workflows/verify.yml
name: Verify Models

on:
  push:
    paths:
      - 'metadata/mathematical_models/**'

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: pip install dashscope
      - name: Verify models
        env:
          DASHSCOPE_API_KEY: ${{ secrets.DASHSCOPE_API_KEY }}
        run: |
          chmod +x qwen-cli.sh
          ./qwen-cli.sh verify-all
```

---

## API Reference

### DashScope Models

| Model | Context | Best For | Cost |
|-------|---------|----------|------|
| qwen-max | 32K | Complex reasoning | $$$ |
| qwen-plus | 32K | Balanced | $$ |
| qwen-turbo | 8K | Fast, cheap | $ |
| qwen-vl-max | 8K | Vision | $$$ |

### Rate Limits

| Model | Requests/min | Tokens/min |
|-------|-------------|------------|
| qwen-max | 10 | 10,000 |
| qwen-plus | 20 | 20,000 |
| qwen-turbo | 50 | 50,000 |

---

## Support

### Documentation

- DashScope Docs: https://help.aliyun.com/zh/dashscope/
- API Reference: https://dashscope.aliyun.com/api
- SDK Docs: https://github.com/aliyun/alibabacloud-dashscope-python-sdk

### Contact

- Console: https://dashscope.console.aliyun.com/
- Support: https://workorder.console.aliyun.com/

---

**Status:** ✅ READY  
**Platform:** Alibaba Cloud DashScope  
**CLI:** qwen-cli.sh  
**Next:** `./qwen-cli.sh config` then `./qwen-cli.sh verify-all`
