import json

with open('pattern_manifest.json', 'r') as f:
    manifest = json.load(f)

patterns = manifest['patterns']
documented = sum(1 for p in patterns if p['doc_file'])

print('='*100)
print(' '*35 + 'PATTERN MANIFEST SUMMARY')
print('='*100)
print(f'Total Patterns: {len(patterns)} | Documented: {documented} | Coverage: {100*documented//len(patterns)}%')
print('='*100)

print('\n📋 FIRST 20 PATTERNS:')
print('-'*100)
for p in patterns[:20]:
    status = '✓' if p['doc_file'] else '✗'
    print(f"{status} {p['pattern_number']:>3}. {p['pattern_name']:40} → {p['code_file']}")

print('\n' + '.'*100)
print(f"... {len(patterns)-40} patterns omitted ...")
print('.'*100)

print('\n📋 LAST 20 PATTERNS:')
print('-'*100)
for p in patterns[-20:]:
    status = '✓' if p['doc_file'] else '✗'
    print(f"{status} {p['pattern_number']:>3}. {p['pattern_name']:40} → {p['code_file']}")

print('\n' + '='*100)
print('CATEGORIES BREAKDOWN')
print('='*100)

categories = {}
for p in patterns:
    cat = p['code_file'].split('/')[1]
    if cat not in categories:
        categories[cat] = {'total': 0, 'documented': 0}
    categories[cat]['total'] += 1
    if p['doc_file']:
        categories[cat]['documented'] += 1

for i, (cat, stats) in enumerate(sorted(categories.items()), 1):
    coverage = 100 * stats['documented'] // stats['total'] if stats['total'] > 0 else 0
    print(f"{i:2}. {cat:30} {stats['total']:3} patterns | {stats['documented']:3} documented ({coverage:3}%)")

print('='*100)
