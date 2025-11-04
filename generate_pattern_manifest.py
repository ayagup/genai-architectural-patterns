"""
Generate a JSON manifest of all patterns with their code files, doc files, and pattern names.
"""

import json
import re
from pathlib import Path
from typing import List, Dict


def extract_pattern_info() -> List[Dict[str, str]]:
    """Extract information about all patterns."""
    base_dir = Path(__file__).parent
    patterns_dir = base_dir / "patterns"
    docs_dir = base_dir / "docs"
    
    pattern_list = []
    
    # Get all Python files in patterns directory
    pattern_files = sorted(patterns_dir.rglob("*.py"))
    
    # Track processed pattern numbers to avoid duplicates
    processed_patterns = set()
    
    for pattern_file in pattern_files:
        # Skip __init__.py files
        if pattern_file.name == "__init__.py":
            continue
        
        # Extract pattern number from filename
        match = re.match(r"^(\d+)_(.+?)(?:_pattern)?\.py$", pattern_file.name)
        if not match:
            continue
        
        pattern_number = match.group(1)
        pattern_name_raw = match.group(2)
        
        # Skip if we've already processed this pattern number
        if pattern_number in processed_patterns:
            continue
        
        processed_patterns.add(pattern_number)
        
        # Format pattern name (replace underscores with spaces and title case)
        pattern_name = pattern_name_raw.replace("_", " ").title()
        
        # Get relative path from base directory
        relative_pattern_path = pattern_file.relative_to(base_dir)
        
        # Construct expected doc file path
        doc_file = docs_dir / f"{pattern_number}_explanation.md"
        relative_doc_path = doc_file.relative_to(base_dir) if doc_file.exists() else None
        
        # Create pattern entry
        pattern_entry = {
            "pattern_number": pattern_number,
            "pattern_name": pattern_name,
            "code_file": str(relative_pattern_path).replace("\\", "/"),
            "doc_file": str(relative_doc_path).replace("\\", "/") if relative_doc_path else None
        }
        
        pattern_list.append(pattern_entry)
    
    # Sort by pattern number (as integer)
    pattern_list.sort(key=lambda x: int(x["pattern_number"]))
    
    return pattern_list


def main():
    """Main function to generate the JSON manifest."""
    print("Generating pattern manifest...")
    
    # Extract pattern information
    patterns = extract_pattern_info()
    
    # Create manifest structure
    manifest = {
        "title": "Agentic Architectural Patterns",
        "description": "Comprehensive collection of agentic architectural patterns with documentation",
        "total_patterns": len(patterns),
        "patterns": patterns
    }
    
    # Save to JSON file
    output_file = Path(__file__).parent / "pattern_manifest.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Manifest generated successfully!")
    print(f"  Total patterns: {len(patterns)}")
    print(f"  Output file: {output_file}")
    
    # Print summary by category
    categories = {}
    for pattern in patterns:
        code_file = pattern["code_file"]
        category = code_file.split("/")[1] if "/" in code_file else "uncategorized"
        categories[category] = categories.get(category, 0) + 1
    
    print("\n📊 Patterns by category:")
    for category, count in sorted(categories.items()):
        print(f"  {category}: {count} patterns")
    
    # Check documentation coverage
    documented = sum(1 for p in patterns if p["doc_file"])
    print(f"\n📝 Documentation coverage: {documented}/{len(patterns)} ({100*documented//len(patterns)}%)")


if __name__ == "__main__":
    main()
