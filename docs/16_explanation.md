# Pattern 16: 16 Message Passing - Line-by-Line Explanation

## Overview

Pattern 16: Message Passing Pattern

Direct point-to-point communication between agents through message channels.
Agents send and receive messages asynchronously via mailboxes/queues.

---

## Code Structure Analysis

### File Information
- **Pattern Number**: 16
- **Pattern Name**: 16 Message Passing
- **File Path**: `patterns\communication\16_message_passing.py`
- **Total Lines**: 206

---

## Detailed Code Explanation

### Module Docstring

```python
"""
Pattern 16: Message Passing Pattern

Direct point-to-point communication between agents through message channels.
Agents send and receive messages asynchronously via mailboxes/queues.
"""
```

**Explanation**: This module docstring describes the purpose and key features of the 16 Message Passing pattern.

---

### Imports Section

```python
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI  # First 20 imports shown
```

**Explanation**: The module imports necessary dependencies:
- `from typing import Dict, Any, List, Optional`: Type hints for better code documentation
- `from dataclasses import dataclass, field`: Data class decorators for clean data structures
- `from datetime import datetime`: Date and time utilities
- `from langchain_core.prompts import ChatPromptTemplate`: LangChain framework integration
- `from langchain_openai import ChatOpenAI`: LangChain framework integration

---

### Classes

#### Message (Line 17)

**Description**: Message passed between agents.

#### MessageQueue (Line 27)

**Description**: Message queue (mailbox) for an agent.

**Methods**:

##### `__init__` (Line 30)

```python
def __init__(self, max_size):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `max_size`: Parameter for max_size

##### `enqueue` (Line 34)

```python
def enqueue(self, message):
    """Add message to queue."""
```

**Purpose**: Add message to queue.

**Parameters**:
- `self`: Instance reference
- `message`: Parameter for message

##### `dequeue` (Line 38)

```python
def dequeue(self):
    """Get next message from queue."""
```

**Purpose**: Get next message from queue.

**Parameters**:
- `self`: Instance reference

##### `peek` (Line 46)

```python
def peek(self):
    """Peek at next message without removing."""
```

**Purpose**: Peek at next message without removing.

**Parameters**:
- `self`: Instance reference

##### `size` (Line 50)

```python
def size(self):
    """Get queue size."""
```

**Purpose**: Get queue size.

**Parameters**:
- `self`: Instance reference

#### MessagePassingAgent (Line 55)

**Description**: Agent with message passing capabilities.

**Methods**:

##### `__init__` (Line 58)

```python
def __init__(self, name, role, model_name):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference
- `name`: Identifier or label
- `role`: Parameter for role
- `model_name`: LLM model to use (e.g., "gpt-4")

##### `send` (Line 65)

```python
def send(self, receiver, content, message_type):
    """Send message to another agent."""
```

**Purpose**: Send message to another agent.

**Parameters**:
- `self`: Instance reference
- `receiver`: Parameter for receiver
- `content`: Parameter for content
- `message_type`: Parameter for message_type

##### `receive` (Line 78)

```python
def receive(self):
    """Receive next message from mailbox."""
```

**Purpose**: Receive next message from mailbox.

**Parameters**:
- `self`: Instance reference

##### `process_message` (Line 82)

```python
def process_message(self, message):
    """Process received message using LLM."""
```

**Purpose**: Process received message using LLM.

**Parameters**:
- `self`: Instance reference
- `message`: Parameter for message

##### `check_messages` (Line 96)

```python
def check_messages(self):
    """Check number of pending messages."""
```

**Purpose**: Check number of pending messages.

**Parameters**:
- `self`: Instance reference

#### MessagePassingPattern (Line 101)

**Description**: Message Passing Pattern - Asynchronous agent communication.

Agents communicate by sending messages that are queued in mailboxes.
Each agent has its own message queue for asynchronous processing.

**Methods**:

##### `__init__` (Line 109)

```python
def __init__(self):
    """No method docstring."""
```

**Purpose**: No method docstring.

**Parameters**:
- `self`: Instance reference

##### `register_agent` (Line 113)

```python
def register_agent(self, agent):
    """Register agent with message passing system."""
```

**Purpose**: Register agent with message passing system.

**Parameters**:
- `self`: Instance reference
- `agent`: Parameter for agent

##### `route_message` (Line 118)

```python
def route_message(self, message):
    """Route message to recipient's mailbox."""
```

**Purpose**: Route message to recipient's mailbox.

**Parameters**:
- `self`: Instance reference
- `message`: Parameter for message

##### `process_all_messages` (Line 128)

```python
def process_all_messages(self):
    """Process all pending messages for all agents."""
```

**Purpose**: Process all pending messages for all agents.

**Parameters**:
- `self`: Instance reference

##### `get_statistics` (Line 140)

```python
def get_statistics(self):
    """Get messaging statistics."""
```

**Purpose**: Get messaging statistics.

**Parameters**:
- `self`: Instance reference

##### `run` (Line 150)

```python
def run(self, scenario):
    """Execute message passing scenario."""
```

**Purpose**: Execute message passing scenario.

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
pattern = Message(name="example", model_name="gpt-4")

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
