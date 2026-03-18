# Qwen CLI Installation Guide
## Global Installation - Access from Anywhere

---

## Method 1: pipx (Recommended)

**Best for:** Isolated, global CLI installation

```bash
# Install pipx (if not installed)
brew install pipx
pipx ensurepath

# Install qwen-cli
pipx install /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic

# Or from anywhere after cloning
pipx install git+https://github.com/youruser/QuranFrontier.git#subdirectory=corpus/pre-quranic
```

**Verify:**
```bash
qwen-cli --help
```

---

## Method 2: pip with --user

**Best for:** Simple installation without pipx

```bash
# Install with --user flag
pip3 install --user -e /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic

# Add to PATH (add to ~/.zshrc or ~/.bashrc)
export PATH=$PATH:$HOME/.local/bin
```

**Verify:**
```bash
qwen-cli --help
```

---

## Method 3: Virtual Environment

**Best for:** Development, testing

```bash
# Create virtual environment
python3 -m venv ~/venvs/qwen-cli

# Activate
source ~/venvs/qwen-cli/bin/activate

# Install
pip install -e /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic

# Use (while venv is active)
qwen-cli verify --all
```

---

## Method 4: Direct Script (No Installation)

**Best for:** Quick testing without installation

```bash
# Run directly
python3 /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/qwen_cli/main.py --help

# Or create alias (add to ~/.zshrc)
alias qwen-cli='python3 /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/qwen_cli/main.py'
```

---

## Post-Installation

### 1. Configure API Key

```bash
qwen-cli config
# Enter your DashScope API key when prompted
```

### 2. Verify Installation

```bash
qwen-cli status
```

Expected output:
```
┌─────────────────────────────────────┐
│      Qwen CLI Status                │
├──────────────────┬──────────────────┤
│ Setting          │ Value            │
├──────────────────┼──────────────────┤
│ API Key          │ sk-xxxxx...xxxx  │
│ Model            │ qwen-max         │
│ Timeout          │ 120s             │
│ Models Available │ 13               │
└──────────────────┴──────────────────┘
```

### 3. Test Verification

```bash
qwen-cli verify yoruba_ifa_math
```

---

## Troubleshooting

### Command Not Found

```bash
# For pipx installation
pipx ensurepath
source ~/.zshrc

# For --user installation
export PATH=$PATH:$HOME/.local/bin
echo 'export PATH=$PATH:$HOME/.local/bin' >> ~/.zshrc
```

### Permission Denied

```bash
# Use pipx instead of sudo pip
pipx install /path/to/pre-quranic

# Or use --user flag
pip3 install --user -e /path/to/pre-quranic
```

### Import Errors

```bash
# Reinstall dependencies
pip3 install --force-reinstall -e /path/to/pre-quranic
```

---

## Uninstall

```bash
# If installed with pipx
pipx uninstall qwen-cli

# If installed with pip --user
pip3 uninstall --user qwen-cli

# Remove config
rm -rf ~/.qwen_cli
```

---

## Update

```bash
# With pipx
pipx upgrade qwen-cli

# With pip --user
pip3 install --user -e /path/to/pre-quranic --upgrade
```

---

## Usage Examples

### From Any Directory

```bash
# Navigate anywhere
cd /tmp

# qwen-cli works from anywhere
qwen-cli status
qwen-cli list
qwen-cli verify --all
```

### In Scripts

```bash
#!/bin/bash
# Use in automation scripts

qwen-cli verify --all
RESULT=$?

if [ $RESULT -eq 0 ]; then
    echo "Verification successful"
else
    echo "Verification failed"
fi
```

### In Python

```python
import subprocess

# Run verification
result = subprocess.run(['qwen-cli', 'verify', '--all'], capture_output=True)

# Check output
print(result.stdout)
```

---

## Configuration Files

| Location | Purpose |
|----------|---------|
| `~/.qwen_cli/config.json` | API key, model settings |
| `~/.qwen_cli/key_status.json` | Key quota status |
| `corpus/pre-quranic/output/qwen_cli/` | Verification results |

---

**Status:** ✅ READY FOR INSTALLATION  
**Recommended:** `pipx install /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic`  
**Next:** Run installation, then `qwen-cli config`
