"""Check implementation status of all patterns."""

import os
from pathlib import Path

# Count implemented vs stub patterns
categories = {}
for cat_dir in Path('patterns').iterdir():
    if cat_dir.is_dir() and not cat_dir.name.startswith('__'):
        files = list(cat_dir.glob('*.py'))
        files = [f for f in files if f.name != '__init__.py']
        implemented = 0
        for f in files:
            try:
                content = f.read_text(encoding='utf-8', errors='ignore')
                # Check if truly implemented (has substantial code, not just TODO)
                if 'TODO' not in content and len(content) > 1000:
                    implemented += 1
            except:
                pass
        categories[cat_dir.name] = {'total': len(files), 'implemented': implemented}

print('=' * 70)
print('IMPLEMENTATION STATUS SUMMARY')
print('=' * 70)
total_all = 0
impl_all = 0
for cat, data in sorted(categories.items()):
    pct = (data['implemented'] / data['total'] * 100) if data['total'] > 0 else 0
    status = '✅' if data['implemented'] == data['total'] else '🔄' if data['implemented'] > 0 else '❌'
    print(f"{status} {cat:35s}: {data['implemented']:2d}/{data['total']:2d} ({pct:5.1f}%)")
    total_all += data['total']
    impl_all += data['implemented']

print('=' * 70)
print(f'TOTAL: {impl_all}/{total_all} ({impl_all/total_all*100:.1f}%)')
print('=' * 70)
