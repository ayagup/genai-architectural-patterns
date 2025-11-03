import os
import re
from pathlib import Path

def analyze_pattern_quality(file_path):
    '''Analyze if a pattern is fully implemented or just a stub.'''
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = len(content.split('\n'))
    
    # Indicators of minimal implementation
    has_generic_prompt = 'You are implementing' in content and 'pattern' in content.lower()
    class_count = len(re.findall(r'^class \w+', content, re.MULTILINE))
    dataclass_count = len(re.findall(r'@dataclass', content))
    method_count = len(re.findall(r'    def \w+\(', content))
    
    # Quality indicators
    has_state_machine = 'StateGraph' in content and 'workflow' in content.lower()
    has_multiple_agents = class_count >= 3 or dataclass_count >= 2
    has_complex_logic = lines > 200 and method_count > 5
    
    quality_score = 0
    if has_complex_logic: quality_score += 3
    if has_multiple_agents: quality_score += 2
    if has_state_machine: quality_score += 1
    if not has_generic_prompt: quality_score += 1
    if lines > 150: quality_score += 1
    
    return {
        'lines': lines,
        'classes': class_count,
        'dataclasses': dataclass_count,
        'methods': method_count,
        'quality_score': quality_score,
        'needs_enhancement': quality_score < 4 or (has_generic_prompt and lines < 150)
    }

def scan_patterns():
    patterns_dir = Path('patterns')
    results = {'needs_enhancement': [], 'well_implemented': []}
    
    for category_dir in sorted(patterns_dir.iterdir()):
        if not category_dir.is_dir() or category_dir.name.startswith('__'):
            continue
        
        for pattern_file in sorted(category_dir.glob('*.py')):
            if pattern_file.name.startswith('__'):
                continue
            
            try:
                analysis = analyze_pattern_quality(pattern_file)
                relative_path = str(pattern_file).replace('\\', '/')
                
                if analysis['needs_enhancement']:
                    results['needs_enhancement'].append({
                        'file': relative_path,
                        'lines': analysis['lines'],
                        'score': analysis['quality_score']
                    })
                else:
                    results['well_implemented'].append(relative_path)
            except Exception as e:
                print(f'Error analyzing {pattern_file}: {e}')
    
    return results

if __name__ == '__main__':
    print('=== Analyzing Pattern Implementation Quality ===\n')
    results = scan_patterns()
    
    print(f'Well-Implemented Patterns: {len(results["well_implemented"])}')
    print(f'Patterns Needing Enhancement: {len(results["needs_enhancement"])}\n')
    
    if results['needs_enhancement']:
        print('=== Patterns Needing Enhancement (Top 20) ===')
        sorted_patterns = sorted(results['needs_enhancement'], key=lambda x: x['score'])
        for i, pattern in enumerate(sorted_patterns[:20], 1):
            print(f'{i}. {pattern["file"]} (Lines: {pattern["lines"]}, Score: {pattern["score"]})')
        
        print(f'\n... and {len(sorted_patterns) - 20} more patterns need enhancement.')
