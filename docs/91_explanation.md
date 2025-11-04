# Pattern 91: 91 Tool Using Agent - Line-by-Line Explanation

## Overview

Pattern 91: Tool-Using Agent Pattern

Agents that can use external tools to extend their capabilities.
Integrates with LangChain's tool system for dynamic tool selection and execution.

---

## Code Structure Analysis

### File Information
- **Pattern Number**: 91
- **Pattern Name**: 91 Tool Using Agent
- **File Path**: `patterns\tool_resource\91_tool_using_agent.py`
- **Total Lines**: 271

---

## Detailed Code Explanation

### Module Docstring

```python
"""
Pattern 91: Tool-Using Agent Pattern

Agents that can use external tools to extend their capabilities.
Integrates with LangChain's tool system for dynamic tool selection and execution.
"""
```

**Explanation**: This module docstring describes the purpose and key features of the 91 Tool Using Agent pattern.

---

### Imports Section

```python
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import Tool, StructuredTool
from langchain.tools import tool  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
- `from typing import Dict, Any, List, Optional, Callable`: Type hints for better code documentation
- `from dataclasses import dataclass, field`: Data class decorators for clean data structures
- `from datetime import datetime`: Date and time utilities
- `from langchain_core.prompts import ChatPromptTemplate`: LangChain framework integration
- `from langchain_openai import ChatOpenAI`: LangChain framework integration
- `from langchain.agents import AgentExecutor, create_openai_tools_agent`: LangChain framework integration
- `from langchain_core.tools import Tool, StructuredTool`: LangChain framework integration
- `from langchain.tools import tool`: LangChain framework integration

---

### Classes

#### ToolExecution (Line 19)

**Description**: Record of tool execution.

#### ToolUsingAgent (Line 62)

**Description**: Agent that can use tools to accomplish tasks.

**Methods**:

##### `__init__` (Line 65)

```python
def __init__(self, name, tools, model_name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `tools`: Parameter for tools
- `model_name`: LLM model to use (e.g., "gpt-4")

##### `execute_task` (Line 89)

```python
def execute_task(self, task):
    """Execute task using available tools."""
```

**Purpose**: Execute task using available tools.

**Parameters**:
- `self`: Instance reference
- `task`: Parameter for task

##### `_extract_tools_used` (Line 128)

```python
def _extract_tools_used(self, result):
    """Extract which tools were used from result."""
```

**Purpose**: Extract which tools were used from result.

**Parameters**:
- `self`: Instance reference
- `result`: Parameter for result

#### ToolUsingAgentPattern (Line 139)

**Description**: Tool-Using Agent Pattern - Extend agent capabilities with tools.

Agents can dynamically select and use tools based on task requirements.
Integrates with LangChain's tool system for seamless tool calling.

**Methods**:

##### `__init__` (Line 147)

```python
def __init__(self):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference

##### `register_tool` (Line 151)

```python
def register_tool(self, tool):
    """Register a tool for agents to use."""
```

**Purpose**: Register a tool for agents to use.

**Parameters**:
- `self`: Instance reference
- `tool`: Parameter for tool

##### `create_agent` (Line 155)

```python
def create_agent(self, name, tool_names):
    """Create agent with specified tools."""
```

**Purpose**: Create agent with specified tools.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `tool_names`: Parameter for tool_names

##### `execute_with_agent` (Line 168)

```python
def execute_with_agent(self, agent_name, task):
    """Execute task with specific agent."""
```

**Purpose**: Execute task with specific agent.

**Parameters**:
- `self`: Instance reference
- `agent_name`: Parameter for agent_name
- `task`: Parameter for task

##### `run` (Line 186)

```python
def run(self, scenario):
    """Execute tool-using agent pattern."""
```

**Purpose**: Execute tool-using agent pattern.

**Parameters**:
- `self`: Instance reference
- `scenario`: Parameter for scenario


---

### Functions

#### `calculator` (Line 31)

```python
def calculator(expression):
    """Evaluate a mathematical expression. Input should be a valid Python expression."""
```

**Purpose**: Evaluate a mathematical expression. Input should be a valid Python expression.

#### `web_search` (Line 41)

```python
def web_search(query):
    """Search the web for information. Returns simulated search results."""
```

**Purpose**: Search the web for information. Returns simulated search results.

#### `get_weather` (Line 48)

```python
def get_weather(location):
    """Get current weather for a location."""
```

**Purpose**: Get current weather for a location.

#### `text_analyzer` (Line 55)

```python
def text_analyzer(text):
    """Analyze text and return statistics."""
```

**Purpose**: Analyze text and return statistics.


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
pattern = ToolExecution(name="example", model_name="gpt-4")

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
