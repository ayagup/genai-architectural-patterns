# Pattern 22: 22 Competitive Agent - Line-by-Line Explanation

## Overview

Pattern 22: Competitive Agent Pattern

Agents compete for resources, tasks, or market share.
Features strategies, performance metrics, and competitive dynamics.

---

## Code Structure Analysis

### File Information
- **Pattern Number**: 22
- **Pattern Name**: 22 Competitive Agent
- **File Path**: `patterns\collaboration\22_competitive_agent.py`
- **Total Lines**: 286

---

## Detailed Code Explanation

### Module Docstring

```python
"""
Pattern 22: Competitive Agent Pattern

Agents compete for resources, tasks, or market share.
Features strategies, performance metrics, and competitive dynamics.
"""
```

**Explanation**: This module docstring describes the purpose and key features of the 22 Competitive Agent pattern.

---

### Imports Section

```python
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
- `from typing import Dict, Any, List, Optional`: Type hints for better code documentation
- `from dataclasses import dataclass, field`: Data class decorators for clean data structures
- `from datetime import datetime`: Date and time utilities
- `from enum import Enum`: Enumeration support for fixed sets of values
- `from langchain_core.prompts import ChatPromptTemplate`: LangChain framework integration
- `from langchain_openai import ChatOpenAI`: LangChain framework integration

---

### Enumerations

#### CompetitionType (Line 17)

```python
class CompetitionType(Enum):
    ZERO_SUM
    NON_ZERO_SUM
    TOURNAMENT
    CONTINUOUS
```

**Purpose**: Type of competition.

**Values**:
- `ZERO_SUM`: Represents zero sum
- `NON_ZERO_SUM`: Represents non zero sum
- `TOURNAMENT`: Represents tournament
- `CONTINUOUS`: Represents continuous


---

### Classes

#### CompetitionType (Line 17)

**Description**: Type of competition.

#### CompetitiveResource (Line 26)

**Description**: Resource being competed for.

#### CompetitiveStrategy (Line 36)

**Description**: Strategy used by competitive agent.

#### CompetitionResult (Line 45)

**Description**: Result of competitive action.

#### CompetitiveAgent (Line 55)

**Description**: Agent that competes with others.

**Methods**:

##### `__init__` (Line 58)

```python
def __init__(self, name, strategy, initial_score, model_name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `strategy`: Parameter for strategy
- `initial_score`: Parameter for initial_score
- `model_name`: LLM model to use (e.g., "gpt-4")

##### `compete_for_resource` (Line 67)

```python
def compete_for_resource(self, resource, opponents):
    """Compete for a resource, returns bid/effort."""
```

**Purpose**: Compete for a resource, returns bid/effort.

**Parameters**:
- `self`: Instance reference
- `resource`: Parameter for resource
- `opponents`: Parameter for opponents

##### `make_strategic_decision` (Line 83)

```python
def make_strategic_decision(self, situation, competitor_scores):
    """Make strategic decision using LLM."""
```

**Purpose**: Make strategic decision using LLM.

**Parameters**:
- `self`: Instance reference
- `situation`: Parameter for situation
- `competitor_scores`: Parameter for competitor_scores

#### CompetitiveAgentPattern (Line 106)

**Description**: Competitive Agent Pattern - Agent competition and rivalry.

Agents compete for resources using different strategies.
Supports various competition types and dynamic interactions.

**Methods**:

##### `__init__` (Line 114)

```python
def __init__(self, competition_type):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `competition_type`: Parameter for competition_type

##### `register_agent` (Line 120)

```python
def register_agent(self, agent):
    """Register agent for competition."""
```

**Purpose**: Register agent for competition.

**Parameters**:
- `self`: Instance reference
- `agent`: Parameter for agent

##### `add_resource` (Line 124)

```python
def add_resource(self, resource):
    """Add resource to compete for."""
```

**Purpose**: Add resource to compete for.

**Parameters**:
- `self`: Instance reference
- `resource`: Parameter for resource

##### `run_competition_round` (Line 128)

```python
def run_competition_round(self):
    """Run one round of competition."""
```

**Purpose**: Run one round of competition.

**Parameters**:
- `self`: Instance reference

##### `get_leaderboard` (Line 179)

```python
def get_leaderboard(self):
    """Get current leaderboard."""
```

**Purpose**: Get current leaderboard.

**Parameters**:
- `self`: Instance reference

##### `strategic_interaction` (Line 184)

```python
def strategic_interaction(self):
    """Have agents make strategic decisions."""
```

**Purpose**: Have agents make strategic decisions.

**Parameters**:
- `self`: Instance reference

##### `run` (Line 200)

```python
def run(self, scenario, num_rounds):
    """Execute competitive agent pattern."""
```

**Purpose**: Execute competitive agent pattern.

**Parameters**:
- `self`: Instance reference
- `scenario`: Parameter for scenario
- `num_rounds`: Parameter for num_rounds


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
pattern = CompetitionType(name="example", model_name="gpt-4")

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
