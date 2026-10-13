#!/bin/bash
# Verification script for QSM-800–1099 implementation

echo "=== QuranFrontier QSM Module Verification ==="
echo ""

echo "1. Count modules by tier:"
python3 -c "
import os
import re

tiers = {'TIER_1_APPLIED': 0, 'TIER_2_MATHEMATICAL': 0, 'TIER_3_EXPLORATORY': 0}
module_count = 0
test_count = 0

# Count ayah modules
for root, dirs, files in os.walk('science'):
    for file in files:
        if file.endswith('.py') and file.startswith('ayah_') or file.startswith('root_'):
            if 'test_' not in file:
                module_count += 1
                fpath = os.path.join(root, file)
                with open(fpath) as f:
                    content = f.read()
                    for tier in tiers:
                        if f\"SCHOLARLY_TIER = '{tier}'\" in content:
                            tiers[tier] += 1
        elif file.startswith('test_'):
            test_count += 1

print(f'Total modules: {module_count}')
print(f'Total test files: {test_count}')
for tier, count in sorted(tiers.items()):
    print(f'  {tier}: {count}')
"

echo ""
echo "2. QSM-800–839 (ayah) modules:"
ls -1d science/ayah_* 2>/dev/null | wc -l
echo "   Test files:"
ls -1d science/ayah_*/test_*.py 2>/dev/null | wc -l

echo ""
echo "3. QSM-900–999 (root batch 1-3) modules:"
ls -1d science/root_{khlq,rzq,hdy,ghfr,dhb,hkm,qdr,jl,nzl,ml,ksb,akl,shrb,mshy,qd,nzr,sm,qwl,rd,sma,bhr,nhr,shjr,thmr,ma,ryh,njm,hsn,swa,kbr,sghr,qrb,bd,fwq,tht,zhr,btn,hll,hrm,dl}* 2>/dev/null | wc -l

echo ""
echo "4. Running full test suite on new modules..."
python3 -m pytest science/ayah_* science/root_* -q 2>&1 | tail -5

echo ""
echo "=== Verification Complete ==="
