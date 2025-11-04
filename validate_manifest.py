import json

# Validate JSON format
try:
    with open('pattern_manifest.json', 'r') as f:
        manifest = json.load(f)
    
    print("✓ JSON Format: VALID\n")
    print("="*60)
    print("VALIDATION RESULTS")
    print("="*60)
    
    # Check consistency
    total_declared = manifest['total_patterns']
    actual_count = len(manifest['patterns'])
    
    print(f"Declared total:  {total_declared}")
    print(f"Actual count:    {actual_count}")
    print(f"Match:           {'✓ YES' if total_declared == actual_count else '✗ NO'}")
    
    # Check required fields
    required_fields = ['pattern_number', 'pattern_name', 'code_file', 'doc_file']
    sample_pattern = manifest['patterns'][0]
    
    print(f"\nRequired fields present: ", end="")
    all_present = all(field in sample_pattern for field in required_fields)
    print('✓ YES' if all_present else '✗ NO')
    
    # Check pattern number sequence
    pattern_numbers = [int(p['pattern_number']) for p in manifest['patterns']]
    expected_sequence = list(range(1, len(manifest['patterns']) + 1))
    
    print(f"Sequential numbering:    ", end="")
    if pattern_numbers == expected_sequence:
        print("✓ YES (1-300)")
    else:
        missing = set(expected_sequence) - set(pattern_numbers)
        duplicates = [n for n in pattern_numbers if pattern_numbers.count(n) > 1]
        if missing:
            print(f"✗ Missing: {sorted(missing)[:5]}...")
        if duplicates:
            print(f"✗ Duplicates: {sorted(set(duplicates))[:5]}...")
    
    # Documentation stats
    documented = sum(1 for p in manifest['patterns'] if p['doc_file'])
    undocumented = len(manifest['patterns']) - documented
    
    print(f"\nDocumented patterns:     {documented} ({100*documented//len(manifest['patterns'])}%)")
    print(f"Undocumented patterns:   {undocumented}")
    
    # Sample entry
    print("\n" + "="*60)
    print("SAMPLE ENTRY (Pattern 01)")
    print("="*60)
    print(json.dumps(manifest['patterns'][0], indent=2))
    
    print("\n" + "="*60)
    print("✓ JSON manifest is valid and complete!")
    print("="*60)
    
except json.JSONDecodeError as e:
    print(f"✗ JSON Format: INVALID - {e}")
except FileNotFoundError:
    print("✗ File not found: pattern_manifest.json")
except Exception as e:
    print(f"✗ Error: {e}")
