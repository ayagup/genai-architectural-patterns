"""
Pattern 95: Plugin Pattern

Dynamically extend agent capabilities by loading plugins at runtime.
Plugins implement a common interface and can be added/removed without
modifying the core agent.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class Plugin(ABC):
    """Base class for plugins."""
    
    @abstractmethod
    def get_name(self) -> str:
        """Return plugin name."""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Return plugin version."""
        pass
    
    @abstractmethod
    def execute(self, context: Dict[str, Any], input_data: Any) -> Any:
        """Execute plugin functionality."""
        pass
    
    def initialize(self):
        """Optional initialization."""
        pass
    
    def cleanup(self):
        """Optional cleanup."""
        pass


@dataclass
class PluginMetadata:
    """Metadata about an installed plugin."""
    name: str
    version: str
    enabled: bool = True
    load_time: datetime = field(default_factory=datetime.now)
    execution_count: int = 0


class PluginPattern:
    """
    Plugin Pattern - Extensible agent through plugins.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.plugins: Dict[str, Plugin] = {}
        self.metadata: Dict[str, PluginMetadata] = {}
    
    def register_plugin(self, plugin: Plugin):
        """Register a plugin."""
        plugin.initialize()
        name = plugin.get_name()
        self.plugins[name] = plugin
        self.metadata[name] = PluginMetadata(
            name=name,
            version=plugin.get_version()
        )
        print(f"Plugin registered: {name} v{plugin.get_version()}")
    
    def unregister_plugin(self, plugin_name: str):
        """Unregister a plugin."""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].cleanup()
            del self.plugins[plugin_name]
            del self.metadata[plugin_name]
            print(f"Plugin unregistered: {plugin_name}")
    
    def enable_plugin(self, plugin_name: str):
        """Enable a plugin."""
        if plugin_name in self.metadata:
            self.metadata[plugin_name].enabled = True
    
    def disable_plugin(self, plugin_name: str):
        """Disable a plugin."""
        if plugin_name in self.metadata:
            self.metadata[plugin_name].enabled = False
    
    def execute_plugin(self, plugin_name: str, input_data: Any, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a specific plugin."""
        if plugin_name not in self.plugins:
            return {"error": f"Plugin {plugin_name} not found"}
        
        if not self.metadata[plugin_name].enabled:
            return {"error": f"Plugin {plugin_name} is disabled"}
        
        context = context or {}
        
        try:
            result = self.plugins[plugin_name].execute(context, input_data)
            self.metadata[plugin_name].execution_count += 1
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def run(self, task: str) -> Dict[str, Any]:
        """Run task using available plugins."""
        # Use LLM to determine which plugins to use
        plugin_list = [f"{name} ({meta.version})" for name, meta in self.metadata.items() if meta.enabled]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"Available plugins: {', '.join(plugin_list)}. Determine which plugins to use for the task."),
            ("human", "{task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        
        return {
            "task": task,
            "available_plugins": len(plugin_list),
            "recommendation": response.content
        }
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """List all registered plugins."""
        return [
            {
                "name": meta.name,
                "version": meta.version,
                "enabled": meta.enabled,
                "executions": meta.execution_count
            }
            for meta in self.metadata.values()
        ]


# Example plugins
class TextAnalysisPlugin(Plugin):
    """Plugin for text analysis."""
    
    def get_name(self) -> str:
        return "TextAnalysis"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def execute(self, context: Dict[str, Any], input_data: Any) -> Any:
        text = str(input_data)
        return {
            "length": len(text),
            "words": len(text.split()),
            "uppercase": text.upper(),
            "lowercase": text.lower()
        }


class MathPlugin(Plugin):
    """Plugin for math operations."""
    
    def get_name(self) -> str:
        return "Math"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def execute(self, context: Dict[str, Any], input_data: Any) -> Any:
        if isinstance(input_data, (list, tuple)):
            return {
                "sum": sum(input_data),
                "average": sum(input_data) / len(input_data) if input_data else 0,
                "min": min(input_data) if input_data else None,
                "max": max(input_data) if input_data else None
            }
        return {"error": "Input must be a list or tuple"}


class LoggerPlugin(Plugin):
    """Plugin for logging."""
    
    def __init__(self):
        self.logs = []
    
    def get_name(self) -> str:
        return "Logger"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def execute(self, context: Dict[str, Any], input_data: Any) -> Any:
        log_entry = f"[{datetime.now()}] {input_data}"
        self.logs.append(log_entry)
        return {"logged": True, "entry": log_entry}


# Example usage
if __name__ == "__main__":
    print("=== Plugin Pattern Demo ===\n")
    
    pattern = PluginPattern()
    
    # Register plugins
    pattern.register_plugin(TextAnalysisPlugin())
    pattern.register_plugin(MathPlugin())
    pattern.register_plugin(LoggerPlugin())
    
    print(f"\nRegistered plugins: {len(pattern.list_plugins())}\n")
    
    # Execute plugins
    result1 = pattern.execute_plugin("TextAnalysis", "Hello World!")
    print(f"TextAnalysis result: {result1['result']}\n")
    
    result2 = pattern.execute_plugin("Math", [1, 2, 3, 4, 5])
    print(f"Math result: {result2['result']}\n")
    
    result3 = pattern.execute_plugin("Logger", "Task completed successfully")
    print(f"Logger result: {result3['result']}\n")
    
    # List all plugins
    print("=== Plugin Status ===")
    for plugin in pattern.list_plugins():
        print(f"- {plugin['name']} v{plugin['version']}: "
              f"{'enabled' if plugin['enabled'] else 'disabled'}, "
              f"{plugin['executions']} executions")
    
    # Disable and test
    print("\n=== Testing Plugin Disable ===")
    pattern.disable_plugin("Math")
    result4 = pattern.execute_plugin("Math", [1, 2, 3])
    print(f"Attempt to use disabled plugin: {result4}")
