# Pattern 65: 65 Short Term Memory - Line-by-Line Explanation

## Overview

Pattern 65: Short-Term Memory Pattern

Agents maintain temporary memory with rapid decay for immediate task context.
Holds information briefly (seconds to minutes) for active use.

---

## Code Structure Analysis

### File Information
- **Pattern Number**: 65
- **Pattern Name**: 65 Short Term Memory
- **File Path**: `patterns\memory_knowledge\65_short_term_memory.py`
- **Total Lines**: 300

---

## Detailed Code Explanation

### Module Docstring

```python
"""
Pattern 65: Short-Term Memory Pattern

Agents maintain temporary memory with rapid decay for immediate task context.
Holds information briefly (seconds to minutes) for active use.
"""
```

**Explanation**: This module docstring describes the purpose and key features of the 65 Short Term Memory pattern.

---

### Imports Section

```python
from typing import Dict, Any, List, Optional, Deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import deque
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
    import time  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
- `from typing import Dict, Any, List, Optional, Deque`: Type hints for better code documentation
- `from dataclasses import dataclass, field`: Data class decorators for clean data structures
- `from datetime import datetime, timedelta`: Date and time utilities
- `from langchain_core.prompts import ChatPromptTemplate`: LangChain framework integration
- `from langchain_openai import ChatOpenAI`: LangChain framework integration

---

### Classes

#### ShortTermItem (Line 17)

**Description**: Item in short-term memory with automatic decay.

**Methods**:

##### `is_expired` (Line 25)

```python
def is_expired(self):
    """Check if item has expired."""
```

**Purpose**: Check if item has expired.

**Parameters**:
- `self`: Instance reference

##### `time_remaining` (Line 30)

```python
def time_remaining(self):
    """Get remaining time before expiration."""
```

**Purpose**: Get remaining time before expiration.

**Parameters**:
- `self`: Instance reference

#### ShortTermMemory (Line 36)

**Description**: Short-term memory with rapid decay and limited retention.

**Methods**:

##### `__init__` (Line 41)

```python
def __init__(self, capacity, default_ttl):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `capacity`: Parameter for capacity
- `default_ttl`: Parameter for default_ttl

##### `store` (Line 47)

```python
def store(self, item_id, content, ttl):
    """Store item in short-term memory."""
```

**Purpose**: Store item in short-term memory.

**Parameters**:
- `self`: Instance reference
- `item_id`: Parameter for item_id
- `content`: Parameter for content
- `ttl`: Parameter for ttl

##### `retrieve` (Line 65)

```python
def retrieve(self, item_id):
    """Retrieve item from short-term memory."""
```

**Purpose**: Retrieve item from short-term memory.

**Parameters**:
- `self`: Instance reference
- `item_id`: Parameter for item_id

##### `_clean_expired` (Line 85)

```python
def _clean_expired(self):
    """Remove expired items."""
```

**Purpose**: Remove expired items.

**Parameters**:
- `self`: Instance reference

##### `_evict_oldest` (Line 91)

```python
def _evict_oldest(self):
    """Evict oldest item."""
```

**Purpose**: Evict oldest item.

**Parameters**:
- `self`: Instance reference

##### `get_active_items` (Line 101)

```python
def get_active_items(self):
    """Get all non-expired items."""
```

**Purpose**: Get all non-expired items.

**Parameters**:
- `self`: Instance reference

##### `clear` (Line 106)

```python
def clear(self):
    """Clear all short-term memory."""
```

**Purpose**: Clear all short-term memory.

**Parameters**:
- `self`: Instance reference

#### ShortTermMemoryAgent (Line 112)

**Description**: Agent with short-term memory for immediate context.

**Methods**:

##### `__init__` (Line 115)

```python
def __init__(self, name, memory_capacity, default_ttl, model_name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `memory_capacity`: Parameter for memory_capacity
- `default_ttl`: Parameter for default_ttl
- `model_name`: LLM model to use (e.g., "gpt-4")

##### `note` (Line 122)

```python
def note(self, key, value, ttl):
    """Quickly note something in short-term memory."""
```

**Purpose**: Quickly note something in short-term memory.

**Parameters**:
- `self`: Instance reference
- `key`: Parameter for key
- `value`: Parameter for value
- `ttl`: Parameter for ttl

##### `remember` (Line 127)

```python
def remember(self, key):
    """Try to remember from short-term memory."""
```

**Purpose**: Try to remember from short-term memory.

**Parameters**:
- `self`: Instance reference
- `key`: Parameter for key

##### `process_immediate_context` (Line 138)

```python
def process_immediate_context(self, input_text):
    """Process input with immediate short-term memory context."""
```

**Purpose**: Process input with immediate short-term memory context.

**Parameters**:
- `self`: Instance reference
- `input_text`: Parameter for input_text

#### ShortTermMemoryPattern (Line 177)

**Description**: Short-Term Memory Pattern - Temporary rapid-decay memory.

Agents hold information briefly for immediate use, with automatic
expiration and capacity limits mimicking human short-term memory.

**Methods**:

##### `__init__` (Line 185)

```python
def __init__(self):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference

##### `register_agent` (Line 188)

```python
def register_agent(self, agent):
    """Register agent with short-term memory."""
```

**Purpose**: Register agent with short-term memory.

**Parameters**:
- `self`: Instance reference
- `agent`: Parameter for agent

##### `run` (Line 192)

```python
def run(self, scenario):
    """Execute short-term memory pattern."""
```

**Purpose**: Execute short-term memory pattern.

**Parameters**:
- `self`: Instance reference
- `scenario`: Parameter for scenario


---

## Design Patterns Used

- **Strategy Pattern**: Different execution strategies for various scenarios
- **State Pattern**: Managing different states in the workflow
- **Chain of Responsibility**: Sequential processing through workflow nodes
- **Observer Pattern**: Tracking and monitoring pattern execution
- **Factory Pattern**: Creating instances with proper configuration

---

## Usage Example

```python
# Initialize the pattern
pattern = ShortTermItem(name="example", model_name="gpt-4")

# Configure and execute
result = pattern.execute(data={"key": "value"})

# Check results
print(result)
```


---

## Key Concepts

- **LLM Integration**: Uses LangChain/OpenAI for intelligent decision-making
- **Workflow Orchestration**: LangGraph manages execution flow through nodes
- **State Management**: TypedDict defines workflow state structure
- **Error Handling**: Comprehensive error handling and fallback mechanisms
- **Extensibility**: Designed for easy customization and extension

---

## Extension Points

This pattern can be extended by:
1. Adding custom workflow nodes
2. Implementing additional validation logic
3. Integrating with external services
4. Customizing LLM prompts and responses
5. Adding monitoring and logging capabilities
