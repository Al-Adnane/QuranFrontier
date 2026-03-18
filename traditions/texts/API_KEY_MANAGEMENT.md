# API Key Management Guide
## Solving API Key Expiration Issues

**Problem:** DashScope API keys expire too fast  
**Solution:** Long-term key management strategies

---

## 🔑 Why Keys Expire

### Expiration Reasons

| Reason | Timeframe | Solution |
|--------|-----------|----------|
| **Free Trial Key** | 30 days | Upgrade to paid account |
| **Quota Exceeded** | Monthly reset | Buy more quota or wait |
| **Security Rotation** | 90 days | Use RAM Role |
| **Inactive Key** | 90 days no use | Use key regularly |
| **Account Issues** | Immediate | Resolve account problems |

---

## ✅ Long-Term Solutions

### Solution 1: Paid Account (Best for Most Users)

**Benefits:**
- Keys don't expire
- Higher quotas
- Better support
- Priority access

**Steps:**

```bash
# 1. Go to Alibaba Cloud Console
open https://dashscope.console.aliyun.com/

# 2. Upgrade account (add payment method)
# Dashboard → Billing → Add Payment Method

# 3. Create new API Key
# API Key Management → Create Key

# 4. Save key securely
# Download or copy immediately
```

**Cost:**
- Pay-as-you-go
- qwen-max: $0.04/1K tokens
- qwen-plus: $0.012/1K tokens
- qwen-turbo: $0.002/1K tokens
- Minimum: No minimum charge

---

### Solution 2: Multiple Keys (Fallback Strategy)

**Create 3-5 API keys:**

```bash
# Store in config
cat > ~/.qwen_cli/config.json << EOF
{
    "api_keys": [
        "sk-key1xxxxxxxxxxxxxxxx",
        "sk-key2xxxxxxxxxxxxxxxx",
        "sk-key3xxxxxxxxxxxxxxxx"
    ],
    "current_key_index": 0,
    "model": "qwen-max",
    "auto_rotate": true
}
EOF
```

**Auto-rotate script:**

```python
# utils/key_rotation.py
import json
from pathlib import Path

class KeyRotator:
    def __init__(self, config_path='~/.qwen_cli/config.json'):
        self.config_path = Path(config_path).expanduser()
        with open(self.config_path) as f:
            self.config = json.load(f)
    
    def get_current_key(self):
        index = self.config.get('current_key_index', 0)
        keys = self.config.get('api_keys', [])
        return keys[index % len(keys)]
    
    def rotate_key(self):
        self.config['current_key_index'] = \
            (self.config.get('current_key_index', 0) + 1) % len(self.config['api_keys'])
        
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        return self.get_current_key()
    
    def check_quota(self, api_key):
        import requests
        response = requests.get(
            'https://dashscope.aliyuncs.com/api/v1/quota',
            headers={'Authorization': f'Bearer {api_key}'}
        )
        return response.json()
    
    def rotate_if_needed(self):
        current_key = self.get_current_key()
        quota = self.check_quota(current_key)
        
        if quota.get('remaining', 0) < quota.get('total', 1) * 0.1:
            # Less than 10% remaining, rotate
            new_key = self.rotate_key()
            print(f"Rotated to new key: {new_key[:10]}...")
            return new_key
        
        return current_key

# Usage
rotator = KeyRotator()
api_key = rotator.rotate_if_needed()
```

---

### Solution 3: RAM Role (Enterprise)

**For organizations with Alibaba Cloud Enterprise account:**

```bash
# 1. Create RAM Role
# RAM Console → Roles → Create Role
# Select "Alibaba Cloud Account"

# 2. Attach DashScope Permissions
# Add policy: DashScope_Full_Access

# 3. Get STS Token
# Use SDK to get temporary credentials
# Tokens valid for 1 hour (auto-renewable)
```

**Python SDK:**

```python
from aliyunsdkcore.client import AcsClient
from aliyunsdksts.request.v20150401 import AssumeRoleRequest

# Initialize client
client = AcsClient(
    access_key_id='your_access_key',
    access_key_secret='your_secret',
    region_id='cn-hangzhou'
)

# Assume role
request = AssumeRoleRequest.AssumeRoleRequest()
request.set_RoleArn('acs:ram::123456789:role/dashscope-role')
request.set_RoleSessionName('dashscope-session')

response = client.do_action_with_exception(request)

# Get temporary credentials
credentials = json.loads(response)['Credentials']
access_key = credentials['AccessKeyId']
secret = credentials['AccessKeySecret']
token = credentials['SecurityToken']

# Use with DashScope
import dashscope
dashscope.api_key = access_key
# Include token in requests
```

---

### Solution 4: Environment Variable Management

**Use dotenv for secure storage:**

```bash
# Create .env file (never commit to git)
cat > ~/.qwen_cli/.env << EOF
# Primary key
DASHSCOPE_API_KEY=sk-primary-key

# Backup keys
DASHSCOPE_API_KEY_BACKUP_1=sk-backup-key-1
DASHSCOPE_API_KEY_BACKUP_2=sk-backup-key-2

# Key expiry dates (for tracking)
DASHSCOPE_KEY_1_EXPIRY=2026-04-15
DASHSCOPE_KEY_2_EXPIRY=2026-05-15
EOF

# Add to .gitignore
echo '~/.qwen_cli/.env' >> ~/.qwen_cli/.gitignore
```

**Load in Python:**

```python
from dotenv import load_dotenv
import os

load_dotenv(os.path.expanduser('~/.qwen_cli/.env'))

# Get primary key
api_key = os.getenv('DASHSCOPE_API_KEY')

# Get backup if primary fails
if not api_key:
    api_key = os.getenv('DASHSCOPE_API_KEY_BACKUP_1')
```

---

## 🔍 Monitor Key Status

### Check Quota

```bash
#!/bin/bash
# check_quota.sh

API_KEY=$1

response=$(curl -s -X GET \
  https://dashscope.aliyuncs.com/api/v1/quota \
  -H "Authorization: Bearer $API_KEY")

echo $response | jq '.'

# Check if quota is low
remaining=$(echo $response | jq -r '.data.remaining')
total=$(echo $response | jq -r '.data.total')
percentage=$(echo "scale=2; $remaining / $total * 100" | bc)

if (( $(echo "$percentage < 20" | bc -l) )); then
    echo "⚠️  WARNING: Less than 20% quota remaining!"
    echo "Consider rotating to backup key"
fi
```

### Automated Monitoring

```python
# utils/key_monitor.py
import requests
import json
from datetime import datetime
from pathlib import Path

class KeyMonitor:
    def __init__(self, config_path='~/.qwen_cli/config.json'):
        self.config_path = Path(config_path).expanduser()
        with open(self.config_path) as f:
            self.config = json.load(f)
    
    def check_all_keys(self):
        keys = self.config.get('api_keys', [self.config.get('api_key')])
        
        for i, key in enumerate(keys):
            try:
                response = requests.get(
                    'https://dashscope.aliyuncs.com/api/v1/quota',
                    headers={'Authorization': f'Bearer {key}'}
                )
                
                if response.status_code == 200:
                    data = response.json().get('data', {})
                    remaining = data.get('remaining', 0)
                    total = data.get('total', 0)
                    percentage = (remaining / total * 100) if total > 0 else 0
                    
                    print(f"Key {i+1}: {percentage:.1f}% remaining ({remaining}/{total})")
                    
                    if percentage < 20:
                        print(f"  ⚠️  LOW QUOTA - Consider rotation")
                else:
                    print(f"Key {i+1}: Error - {response.status_code}")
            
            except Exception as e:
                print(f"Key {i+1}: Exception - {e}")
    
    def save_status(self):
        status = {
            'last_check': datetime.now().isoformat(),
            'keys': []
        }
        
        # Add status for each key
        # Save to ~/.qwen_cli/key_status.json
        
        with open(self.config_path.parent / 'key_status.json', 'w') as f:
            json.dump(status, f, indent=2)

# Usage
monitor = KeyMonitor()
monitor.check_all_keys()
```

---

## 📅 Key Rotation Schedule

### Recommended Rotation

| Key Type | Rotation Frequency | Reminder |
|----------|-------------------|----------|
| Primary | Every 60 days | 7 days before |
| Backup | Every 90 days | 14 days before |
| Emergency | Every 180 days | 30 days before |

### Calendar Reminders

```bash
# Add to crontab
crontab -e

# Check quota weekly
0 9 * * 1 /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/check_quota.sh

# Rotate key monthly (1st of month)
0 10 1 * * /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/rotate_key.sh

# Renew keys every 60 days
0 11 1 1,3,5,7,9,11 * /Users/mac/Desktop/QuranFrontier/corpus/pre-quranic/renew_keys.sh
```

---

## 🚨 Emergency Procedures

### If All Keys Expire

```bash
# 1. Get temporary key from console
open https://dashscope.console.aliyun.com/apiKey

# 2. Update config immediately
jq '.api_key = "NEW_KEY_HERE"' ~/.qwen_cli/config.json > tmp.json
mv tmp.json ~/.qwen_cli/config.json

# 3. Resume processing
./qwen-cli.sh verify-all
```

### If Account Suspended

```bash
# 1. Contact support
open https://workorder.console.aliyun.com/

# 2. Create support ticket
# Category: DashScope → Account Issues

# 3. Use backup account while waiting
export DASHSCOPE_API_KEY=backup_account_key
```

---

## Best Practices

### DO:
✅ Use paid account for production  
✅ Store multiple backup keys  
✅ Monitor quota weekly  
✅ Rotate keys every 60 days  
✅ Use environment variables  
✅ Set up alerts for low quota  

### DON'T:
❌ Commit keys to git  
❌ Share keys publicly  
❌ Use free trial for production  
❌ Wait until 0% quota  
❌ Use same key everywhere  
❌ Ignore expiry warnings  

---

## Quick Reference

### Check Current Key

```bash
cat ~/.qwen_cli/config.json | jq '.api_key' | cut -c1-20
```

### Update Key

```bash
./qwen-cli.sh config
```

### Check Quota

```bash
curl -X GET \
  https://dashscope.aliyuncs.com/api/v1/quota \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" | jq '.'
```

### Rotate Key

```bash
# Manual rotation
jq '.current_key_index += 1' ~/.qwen_cli/config.json > tmp.json
mv tmp.json ~/.qwen_cli/config.json
```

---

**Status:** ✅ KEY MANAGEMENT READY  
**Next:** Follow Solution 1 (Paid Account) for long-term keys  
**Support:** https://dashscope.console.aliyun.com/
