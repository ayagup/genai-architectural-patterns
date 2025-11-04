# Pattern 66: 66 Knowledge Base - Line-by-Line Explanation

## Overview

Pattern 66: Knowledge Base Pattern

Agents maintain structured knowledge about the world, rules, facts, and relationships.
Supports querying, inference, and reasoning over stored knowledge.

---

## Code Structure Analysis

### File Information
- **Pattern Number**: 66
- **Pattern Name**: 66 Knowledge Base
- **File Path**: `patterns\memory_knowledge\66_knowledge_base.py`
- **Total Lines**: 340

---

## Detailed Code Explanation

### Module Docstring

```python
"""
Pattern 66: Knowledge Base Pattern

Agents maintain structured knowledge about the world, rules, facts, and relationships.
Supports querying, inference, and reasoning over stored knowledge.
"""
```

**Explanation**: This module docstring describes the purpose and key features of the 66 Knowledge Base pattern.

---

### Imports Section

```python
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
- `from typing import Dict, Any, List, Optional, Set`: Type hints for better code documentation
- `from dataclasses import dataclass, field`: Data class decorators for clean data structures
- `from datetime import datetime`: Date and time utilities
- `from enum import Enum`: Enumeration support for fixed sets of values
- `from langchain_core.prompts import ChatPromptTemplate`: LangChain framework integration
- `from langchain_openai import ChatOpenAI`: LangChain framework integration

---

### Enumerations

#### FactType (Line 16)

```python
class FactType(Enum):
    ENTITY
    RELATION
    RULE
    CONCEPT
    PROCEDURE
```

**Purpose**: Type of knowledge fact.

**Values**:
- `ENTITY`: Represents entity
- `RELATION`: Represents relation
- `RULE`: Represents rule
- `CONCEPT`: Represents concept
- `PROCEDURE`: Represents procedure

#### ConfidenceLevel (Line 25)

```python
class ConfidenceLevel(Enum):
    CERTAIN
    HIGH
    MEDIUM
    LOW
    UNCERTAIN
```

**Purpose**: Confidence in knowledge.

**Values**:
- `CERTAIN`: Represents certain
- `HIGH`: Represents high
- `MEDIUM`: Represents medium
- `LOW`: Represents low
- `UNCERTAIN`: Represents uncertain


---

### Classes

#### FactType (Line 16)

**Description**: Type of knowledge fact.

#### ConfidenceLevel (Line 25)

**Description**: Confidence in knowledge.

#### Fact (Line 35)

**Description**: Knowledge fact with metadata.

#### Rule (Line 49)

**Description**: Logical rule for inference.

#### Query (Line 60)

**Description**: Knowledge base query.

#### KnowledgeBase (Line 70)

**Description**: Structured knowledge storage with reasoning.

**Methods**:

##### `__init__` (Line 73)

```python
def __init__(self, name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label

##### `add_fact` (Line 83)

```python
def add_fact(self, fact):
    """Add fact to knowledge base."""
```

**Purpose**: Add fact to knowledge base.

**Parameters**:
- `self`: Instance reference
- `fact`: Parameter for fact

##### `add_rule` (Line 94)

```python
def add_rule(self, rule):
    """Add inference rule."""
```

**Purpose**: Add inference rule.

**Parameters**:
- `self`: Instance reference
- `rule`: Parameter for rule

##### `query_facts` (Line 98)

```python
def query_facts(self, subject, predicate, object):
    """Query facts by subject, predicate, or object."""
```

**Purpose**: Query facts by subject, predicate, or object.

**Parameters**:
- `self`: Instance reference
- `subject`: Parameter for subject
- `predicate`: Parameter for predicate
- `object`: Parameter for object

##### `apply_rules` (Line 118)

```python
def apply_rules(self):
    """Apply inference rules to derive new facts."""
```

**Purpose**: Apply inference rules to derive new facts.

**Parameters**:
- `self`: Instance reference

#### KnowledgeAgent (Line 157)

**Description**: Agent with knowledge base and reasoning capabilities.

**Methods**:

##### `__init__` (Line 160)

```python
def __init__(self, name, model_name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `model_name`: LLM model to use (e.g., "gpt-4")

##### `learn_fact` (Line 166)

```python
def learn_fact(self, subject, predicate, object, fact_type, confidence):
    """Learn new fact."""
```

**Purpose**: Learn new fact.

**Parameters**:
- `self`: Instance reference
- `subject`: Parameter for subject
- `predicate`: Parameter for predicate
- `object`: Parameter for object
- `fact_type`: Parameter for fact_type
- `confidence`: Parameter for confidence

##### `answer_query` (Line 182)

```python
def answer_query(self, question):
    """Answer question using knowledge base and LLM."""
```

**Purpose**: Answer question using knowledge base and LLM.

**Parameters**:
- `self`: Instance reference
- `question`: Parameter for question

#### KnowledgeBasePattern (Line 222)

**Description**: Knowledge Base Pattern - Structured knowledge with reasoning.

Agents maintain facts, rules, and relationships, enabling them to
answer questions through direct lookup and logical inference.

**Methods**:

##### `__init__` (Line 230)

```python
def __init__(self):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference

##### `register_agent` (Line 233)

```python
def register_agent(self, agent):
    """Register agent with knowledge base."""
```

**Purpose**: Register agent with knowledge base.

**Parameters**:
- `self`: Instance reference
- `agent`: Parameter for agent

##### `share_knowledge` (Line 237)

```python
def share_knowledge(self, source_agent, target_agent, fact):
    """Share knowledge between agents."""
```

**Purpose**: Share knowledge between agents.

**Parameters**:
- `self`: Instance reference
- `source_agent`: Parameter for source_agent
- `target_agent`: Parameter for target_agent
- `fact`: Parameter for fact

##### `run` (Line 242)

```python
def run(self, domain):
    """Execute knowledge base pattern."""
```

**Purpose**: Execute knowledge base pattern.

**Parameters**:
- `self`: Instance reference
- `domain`: Parameter for domain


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
pattern = FactType(name="example", model_name="gpt-4")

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
