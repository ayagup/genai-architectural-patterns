"""
Script to generate line-by-line documentation for all patterns.

This script reads all Python files in the patterns/ folder and generates
comprehensive Markdown documentation in the docs/ folder.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Tuple
import ast


class PatternDocumentationGenerator:
    """Generates comprehensive documentation for pattern files."""
    
    def __init__(self, patterns_dir: str, docs_dir: str):
        self.patterns_dir = Path(patterns_dir)
        self.docs_dir = Path(docs_dir)
        self.docs_dir.mkdir(exist_ok=True)
        
        # Already documented patterns
        self.existing_docs = {
            '263', '266', '267', '268', '269', '270', '85'
        }
    
    def extract_pattern_number(self, filename: str) -> str:
        """Extract pattern number from filename."""
        match = re.match(r'(\d+)_', filename)
        return match.group(1) if match else None
    
    def get_all_pattern_files(self) -> List[Tuple[str, Path]]:
        """Get all pattern Python files with their numbers."""
        patterns = []
        
        for root, dirs, files in os.walk(self.patterns_dir):
            # Skip __pycache__ and __init__.py files
            for file in files:
                if file.endswith('.py') and not file.startswith('__'):
                    pattern_num = self.extract_pattern_number(file)
                    if pattern_num and pattern_num not in self.existing_docs:
                        file_path = Path(root) / file
                        patterns.append((pattern_num, file_path))
        
        # Sort by pattern number
        patterns.sort(key=lambda x: int(x[0]))
        return patterns
    
    def read_file_content(self, file_path: Path) -> str:
        """Read file content."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return ""
    
    def extract_docstring(self, content: str) -> str:
        """Extract module docstring."""
        try:
            tree = ast.parse(content)
            docstring = ast.get_docstring(tree)
            return docstring if docstring else "No module docstring available."
        except:
            # Fallback: extract first triple-quoted string
            match = re.search(r'"""(.*?)"""', content, re.DOTALL)
            if match:
                return match.group(1).strip()
            return "No module docstring available."
    
    def extract_imports(self, content: str) -> List[str]:
        """Extract import statements."""
        imports = []
        for line in content.split('\n'):
            stripped = line.strip()
            if stripped.startswith(('import ', 'from ')):
                imports.append(line)
        return imports
    
    def extract_classes(self, content: str) -> List[Dict]:
        """Extract class definitions with methods."""
        try:
            tree = ast.parse(content)
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_info = {
                        'name': node.name,
                        'docstring': ast.get_docstring(node) or "No class docstring.",
                        'methods': [],
                        'lineno': node.lineno
                    }
                    
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            method_info = {
                                'name': item.name,
                                'args': [arg.arg for arg in item.args.args],
                                'docstring': ast.get_docstring(item) or "No method docstring.",
                                'lineno': item.lineno
                            }
                            class_info['methods'].append(method_info)
                    
                    classes.append(class_info)
            
            return classes
        except Exception as e:
            print(f"Error extracting classes: {e}")
            return []
    
    def extract_functions(self, content: str) -> List[Dict]:
        """Extract top-level function definitions."""
        try:
            tree = ast.parse(content)
            functions = []
            
            for node in ast.iter_child_nodes(tree):
                if isinstance(node, ast.FunctionDef):
                    func_info = {
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'docstring': ast.get_docstring(node) or "No function docstring.",
                        'lineno': node.lineno
                    }
                    functions.append(func_info)
            
            return functions
        except Exception as e:
            print(f"Error extracting functions: {e}")
            return []
    
    def extract_enums(self, content: str) -> List[Dict]:
        """Extract Enum definitions."""
        enums = []
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    # Check if it inherits from Enum
                    for base in node.bases:
                        if isinstance(base, ast.Name) and 'Enum' in base.id:
                            enum_info = {
                                'name': node.name,
                                'docstring': ast.get_docstring(node) or "No enum docstring.",
                                'values': [],
                                'lineno': node.lineno
                            }
                            
                            for item in node.body:
                                if isinstance(item, ast.Assign):
                                    for target in item.targets:
                                        if isinstance(target, ast.Name):
                                            enum_info['values'].append(target.id)
                            
                            enums.append(enum_info)
                            break
        except Exception as e:
            print(f"Error extracting enums: {e}")
        
        return enums
    
    def generate_documentation(self, pattern_num: str, file_path: Path) -> str:
        """Generate comprehensive documentation for a pattern."""
        content = self.read_file_content(file_path)
        if not content:
            return None
        
        pattern_name = file_path.stem.replace('_', ' ').title()
        docstring = self.extract_docstring(content)
        imports = self.extract_imports(content)
        enums = self.extract_enums(content)
        classes = self.extract_classes(content)
        functions = self.extract_functions(content)
        
        # Build markdown documentation
        doc = f"""# Pattern {pattern_num}: {pattern_name} - Line-by-Line Explanation

## Overview

{docstring}

---

## Code Structure Analysis

### File Information
- **Pattern Number**: {pattern_num}
- **Pattern Name**: {pattern_name}
- **File Path**: `{file_path.relative_to(self.patterns_dir.parent)}`
- **Total Lines**: {len(content.split(chr(10)))}

---

## Detailed Code Explanation

### Module Docstring

```python
{chr(34)*3}
{docstring}
{chr(34)*3}
```

**Explanation**: This module docstring describes the purpose and key features of the {pattern_name} pattern.

---

### Imports Section

```python
{chr(10).join(imports[:20])}  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
"""
        
        # Add import explanations
        import_categories = {
            'typing': 'Type hints for better code documentation',
            'dataclasses': 'Data class decorators for clean data structures',
            'enum': 'Enumeration support for fixed sets of values',
            'langchain': 'LangChain framework integration',
            'langgraph': 'LangGraph for workflow orchestration',
            'datetime': 'Date and time utilities',
            'json': 'JSON parsing and serialization',
            'pickle': 'Object serialization',
            'base64': 'Binary-to-text encoding'
        }
        
        for imp in imports[:10]:
            for key, desc in import_categories.items():
                if key in imp.lower():
                    doc += f"- `{imp.strip()}`: {desc}\n"
                    break
        
        # Enums
        if enums:
            doc += "\n---\n\n### Enumerations\n\n"
            for enum in enums:
                doc += f"#### {enum['name']} (Line {enum['lineno']})\n\n"
                doc += f"```python\nclass {enum['name']}(Enum):\n"
                for value in enum['values']:
                    doc += f"    {value}\n"
                doc += "```\n\n"
                doc += f"**Purpose**: {enum['docstring']}\n\n"
                if enum['values']:
                    doc += "**Values**:\n"
                    for value in enum['values']:
                        doc += f"- `{value}`: {self._describe_enum_value(value)}\n"
                doc += "\n"
        
        # Classes
        if classes:
            doc += "\n---\n\n### Classes\n\n"
            for cls in classes:
                doc += f"#### {cls['name']} (Line {cls['lineno']})\n\n"
                doc += f"**Description**: {cls['docstring']}\n\n"
                
                if cls['methods']:
                    doc += "**Methods**:\n\n"
                    for method in cls['methods'][:15]:  # First 15 methods
                        doc += f"##### `{method['name']}` (Line {method['lineno']})\n\n"
                        doc += f"```python\ndef {method['name']}({', '.join(method['args'])}):\n"
                        doc += f"    {chr(34)*3}{method['docstring']}{chr(34)*3}\n```\n\n"
                        doc += f"**Purpose**: {method['docstring']}\n\n"
                        
                        if method['args']:
                            doc += "**Parameters**:\n"
                            for arg in method['args']:
                                doc += f"- `{arg}`: {self._describe_parameter(arg)}\n"
                            doc += "\n"
                    
                    if len(cls['methods']) > 15:
                        doc += f"\n*...and {len(cls['methods']) - 15} more methods*\n\n"
        
        # Functions
        if functions:
            doc += "\n---\n\n### Functions\n\n"
            for func in functions[:10]:  # First 10 functions
                doc += f"#### `{func['name']}` (Line {func['lineno']})\n\n"
                doc += f"```python\ndef {func['name']}({', '.join(func['args'])}):\n"
                doc += f"    {chr(34)*3}{func['docstring']}{chr(34)*3}\n```\n\n"
                doc += f"**Purpose**: {func['docstring']}\n\n"
        
        # Design patterns section
        doc += self._generate_design_patterns_section(pattern_name, classes)
        
        # Usage example
        doc += self._generate_usage_section(pattern_name, classes)
        
        # Key concepts
        doc += self._generate_key_concepts_section(pattern_name)
        
        return doc
    
    def _describe_enum_value(self, value: str) -> str:
        """Generate description for enum value."""
        descriptions = {
            'PENDING': 'Initial state, not yet processed',
            'RUNNING': 'Currently executing',
            'COMPLETED': 'Successfully finished',
            'FAILED': 'Execution failed',
            'IDLE': 'Not currently active',
            'ACTIVE': 'Currently operational',
            'ERROR': 'Error severity level',
            'WARNING': 'Warning severity level',
            'INFO': 'Informational severity level'
        }
        return descriptions.get(value, f"Represents {value.lower().replace('_', ' ')}")
    
    def _describe_parameter(self, param: str) -> str:
        """Generate description for parameter."""
        descriptions = {
            'self': 'Instance reference',
            'name': 'Identifier or label',
            'model_name': 'LLM model to use (e.g., "gpt-4")',
            'temperature': 'Randomness in LLM responses (0.0-1.0)',
            'state': 'Current workflow state',
            'data': 'Input data to process',
            'config': 'Configuration settings',
            'args': 'Positional arguments',
            'kwargs': 'Keyword arguments'
        }
        return descriptions.get(param, f"Parameter for {param}")
    
    def _generate_design_patterns_section(self, pattern_name: str, classes: List[Dict]) -> str:
        """Generate design patterns section."""
        doc = "\n---\n\n## Design Patterns Used\n\n"
        
        patterns = [
            ("**Strategy Pattern**", "Different execution strategies for various scenarios"),
            ("**State Pattern**", "Managing different states in the workflow"),
            ("**Chain of Responsibility**", "Sequential processing through workflow nodes"),
            ("**Observer Pattern**", "Tracking and monitoring pattern execution"),
            ("**Factory Pattern**", "Creating instances with proper configuration")
        ]
        
        for pattern, desc in patterns:
            doc += f"- {pattern}: {desc}\n"
        
        return doc
    
    def _generate_usage_section(self, pattern_name: str, classes: List[Dict]) -> str:
        """Generate usage example section."""
        doc = "\n---\n\n## Usage Example\n\n"
        
        if classes:
            main_class = classes[0]['name']
            doc += f"```python\n"
            doc += f"# Initialize the pattern\n"
            doc += f"pattern = {main_class}(name=\"example\", model_name=\"gpt-4\")\n\n"
            doc += f"# Configure and execute\n"
            doc += f"result = pattern.execute(data={{\"key\": \"value\"}})\n\n"
            doc += f"# Check results\n"
            doc += f"print(result)\n"
            doc += f"```\n\n"
        else:
            doc += "```python\n# Usage example not available\n```\n\n"
        
        return doc
    
    def _generate_key_concepts_section(self, pattern_name: str) -> str:
        """Generate key concepts section."""
        doc = "\n---\n\n## Key Concepts\n\n"
        
        concepts = [
            ("**LLM Integration**", "Uses LangChain/OpenAI for intelligent decision-making"),
            ("**Workflow Orchestration**", "LangGraph manages execution flow through nodes"),
            ("**State Management**", "TypedDict defines workflow state structure"),
            ("**Error Handling**", "Comprehensive error handling and fallback mechanisms"),
            ("**Extensibility**", "Designed for easy customization and extension")
        ]
        
        for concept, desc in concepts:
            doc += f"- {concept}: {desc}\n"
        
        doc += "\n---\n\n## Extension Points\n\n"
        doc += "This pattern can be extended by:\n"
        doc += "1. Adding custom workflow nodes\n"
        doc += "2. Implementing additional validation logic\n"
        doc += "3. Integrating with external services\n"
        doc += "4. Customizing LLM prompts and responses\n"
        doc += "5. Adding monitoring and logging capabilities\n"
        
        return doc
    
    def save_documentation(self, pattern_num: str, content: str) -> bool:
        """Save documentation to file."""
        if not content:
            return False
        
        filename = f"{pattern_num}_explanation.md"
        filepath = self.docs_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ Created: {filename}")
            return True
        except Exception as e:
            print(f"✗ Error saving {filename}: {e}")
            return False
    
    def generate_all_documentation(self, max_patterns: int = None):
        """Generate documentation for all patterns."""
        patterns = self.get_all_pattern_files()
        
        if max_patterns:
            patterns = patterns[:max_patterns]
        
        print(f"\n{'='*60}")
        print(f"Pattern Documentation Generator")
        print(f"{'='*60}")
        print(f"Found {len(patterns)} patterns to document")
        print(f"Already documented: {len(self.existing_docs)} patterns")
        print(f"{'='*60}\n")
        
        success_count = 0
        failed_count = 0
        
        for i, (pattern_num, file_path) in enumerate(patterns, 1):
            print(f"[{i}/{len(patterns)}] Processing Pattern {pattern_num}: {file_path.name}")
            
            try:
                doc_content = self.generate_documentation(pattern_num, file_path)
                if self.save_documentation(pattern_num, doc_content):
                    success_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                print(f"✗ Error processing {file_path.name}: {e}")
                failed_count += 1
        
        print(f"\n{'='*60}")
        print(f"Documentation Generation Complete")
        print(f"{'='*60}")
        print(f"✓ Successfully created: {success_count} files")
        print(f"✗ Failed: {failed_count} files")
        print(f"Total documented: {success_count + len(self.existing_docs)} patterns")
        print(f"{'='*60}\n")


def main():
    """Main function to run documentation generation."""
    import sys
    
    # Get base directory
    base_dir = Path(__file__).parent
    patterns_dir = base_dir / "patterns"
    docs_dir = base_dir / "docs"
    
    # Check if patterns directory exists
    if not patterns_dir.exists():
        print(f"Error: patterns directory not found at {patterns_dir}")
        sys.exit(1)
    
    # Create generator
    generator = PatternDocumentationGenerator(str(patterns_dir), str(docs_dir))
    
    # Get number of patterns to generate from command line
    max_patterns = None
    if len(sys.argv) > 1:
        try:
            max_patterns = int(sys.argv[1])
            print(f"Limiting to first {max_patterns} patterns")
        except ValueError:
            print("Invalid number provided, generating all patterns")
    
    # Generate all documentation
    generator.generate_all_documentation(max_patterns)


if __name__ == "__main__":
    main()
