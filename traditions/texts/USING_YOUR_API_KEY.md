# Using Your Alibaba Cloud API Key

**Status:** API Key Already Configured ✅

---

## Current Configuration

```bash
qwen-cli config --show
```

**Current Key:** `sk-sp-77fe...048a`  
**Model:** `qwen-max`

---

## Update Your API Key (If Needed)

### Method 1: Interactive Configuration

```bash
qwen-cli config
```

You'll be prompted to enter your API key securely.

### Method 2: Command Line

```bash
qwen-cli config --api-key sk-your_new_key_here
```

### Method 3: Environment Variable

```bash
# Temporary (current session)
export DASHSCOPE_API_KEY=sk-your_new_key_here

# Permanent (add to ~/.zshrc)
echo 'export DASHSCOPE_API_KEY=sk-your_new_key_here' >> ~/.zshrc
source ~/.zshrc
```

---

## Test Your API Key

### Check Quota

```bash
curl -X GET \
  https://dashscope.aliyuncs.com/api/v1/quota \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" | jq '.'
```

### Test Verification

```bash
# Verify single model
qwen-cli verify yoruba_ifa_math

# Check output
cat output/qwen_cli/yoruba_ifa_math/verification.json
```

---

## Your API Key Details

| Property | Value |
|----------|-------|
| **Key Type** | Alibaba Cloud DashScope |
| **Prefix** | `sk-sp-` |
| **Status** | Configured ✅ |
| **Model** | qwen-max |
| **Location** | `~/.qwen_cli/config.json` |

---

## Quick Start Verification

### 1. List Available Models

```bash
qwen-cli list
```

### 2. Verify All Models

```bash
qwen-cli verify --all
```

### 3. View Results

```bash
# Summary
cat output/qwen_cli/summary.json

# Individual results
cat output/qwen_cli/yoruba_ifa_math/verification.json
```

---

## Cost Management

### Check Current Quota

```bash
open https://dashscope.console.aliyun.com/quota
```

### Estimate Costs (12 Models)

| Model | Estimated Cost |
|-------|---------------|
| qwen-turbo | ~$3-5 |
| qwen-plus | ~$15-25 |
| qwen-max | ~$50-80 |

### Reduce Costs

```bash
# Use qwen-plus instead of qwen-max
qwen-cli config
# Set model to: qwen-plus
```

---

## Troubleshooting

### API Key Expired

```bash
# Get new key from console
open https://dashscope.console.aliyun.com/apiKey

# Update configuration
qwen-cli config
```

### Quota Exceeded

```bash
# Check quota
open https://dashscope.console.aliyun.com/quota

# Options:
# 1. Wait for next month
# 2. Purchase more quota
# 3. Use qwen-turbo (cheaper)
```

### Invalid API Key

```bash
# Verify key format (should start with sk-)
qwen-cli config --show

# Update if needed
qwen-cli config
```

---

## Security Best Practices

✅ **DO:**
- Keep your API key secret
- Use environment variables in scripts
- Rotate keys every 60 days
- Monitor quota usage

❌ **DON'T:**
- Commit API keys to git
- Share keys publicly
- Use keys in client-side code
- Leave keys in plain text files

---

## Next Steps

1. **Test your key:**
   ```bash
   qwen-cli verify yoruba_ifa_math
   ```

2. **Run full verification:**
   ```bash
   qwen-cli verify --all
   ```

3. **Review results:**
   ```bash
   open output/qwen_cli/summary.json
   ```

---

**Status:** ✅ READY TO USE  
**API Key:** Configured  
**Next:** `qwen-cli verify --all`
