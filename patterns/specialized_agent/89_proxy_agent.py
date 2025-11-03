"""
Pattern 89: Proxy Agent Pattern

Acts as an intermediary controlling access to another agent or service.
Features access control, caching, logging, and lazy initialization.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class AccessLevel(Enum):
    """Access control levels."""
    PUBLIC = "public"
    PRIVATE = "private"
    RESTRICTED = "restricted"
    ADMIN = "admin"


@dataclass
class CacheEntry:
    """Cached response entry."""
    key: str
    value: Any
    timestamp: datetime = field(default_factory=datetime.now)
    hits: int = 0
    ttl_seconds: int = 300  # 5 minutes default
    
    def is_expired(self) -> bool:
        """Check if cache entry has expired."""
        return datetime.now() > self.timestamp + timedelta(seconds=self.ttl_seconds)


@dataclass
class AccessRequest:
    """Access request record."""
    user: str
    operation: str
    access_level: AccessLevel
    allowed: bool
    timestamp: datetime = field(default_factory=datetime.now)


class RealAgent:
    """The real agent being proxied."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.initialized = False
        self.operation_count = 0
    
    def initialize(self):
        """Expensive initialization (lazy loaded)."""
        if not self.initialized:
            print(f"   {self.name}: Performing expensive initialization...")
            self.initialized = True
    
    def execute(self, operation: str, params: Dict[str, Any]) -> str:
        """Execute real operation."""
        if not self.initialized:
            self.initialize()
        
        self.operation_count += 1
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Execute the requested operation."),
            ("human", "Operation: {operation}\nParameters: {params}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"operation": operation, "params": str(params)})
        
        return response.content


class ProxyAgent:
    """Proxy agent that controls access to real agent."""
    
    def __init__(self, name: str, real_agent: RealAgent):
        self.name = name
        self.real_agent = real_agent
        self.cache: Dict[str, CacheEntry] = {}
        self.access_log: List[AccessRequest] = []
        self.permissions: Dict[str, List[str]] = {
            "public_ops": ["read", "list", "search"],
            "restricted_ops": ["write", "update"],
            "admin_ops": ["delete", "admin"]
        }
    
    def check_access(self, user: str, operation: str, user_level: AccessLevel) -> bool:
        """Check if user has access to operation."""
        # Public operations
        if operation in self.permissions["public_ops"]:
            allowed = True
        # Restricted operations
        elif operation in self.permissions["restricted_ops"]:
            allowed = user_level in [AccessLevel.RESTRICTED, AccessLevel.ADMIN]
        # Admin operations
        elif operation in self.permissions["admin_ops"]:
            allowed = user_level == AccessLevel.ADMIN
        else:
            allowed = True  # Unknown operations allowed by default
        
        # Log access request
        self.access_log.append(AccessRequest(
            user=user,
            operation=operation,
            access_level=user_level,
            allowed=allowed
        ))
        
        return allowed
    
    def get_from_cache(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        if key in self.cache:
            entry = self.cache[key]
            if not entry.is_expired():
                entry.hits += 1
                print(f"   {self.name}: Cache hit! (hits: {entry.hits})")
                return entry.value
            else:
                del self.cache[key]
                print(f"   {self.name}: Cache expired")
        return None
    
    def put_in_cache(self, key: str, value: Any, ttl_seconds: int = 300):
        """Put value in cache."""
        self.cache[key] = CacheEntry(key=key, value=value, ttl_seconds=ttl_seconds)
        print(f"   {self.name}: Cached result (TTL: {ttl_seconds}s)")
    
    def execute(self, user: str, user_level: AccessLevel, operation: str, 
                params: Dict[str, Any], use_cache: bool = True) -> Optional[str]:
        """Execute operation through proxy."""
        print(f"\n   {self.name}: Proxy request from {user}")
        print(f"   Operation: {operation}, Access Level: {user_level.value}")
        
        # Check access
        if not self.check_access(user, operation, user_level):
            print(f"   {self.name}: Access DENIED")
            return None
        
        print(f"   {self.name}: Access granted")
        
        # Check cache
        if use_cache and operation == "read":
            cache_key = f"{operation}:{str(params)}"
            cached_result = self.get_from_cache(cache_key)
            if cached_result is not None:
                return cached_result
        
        # Forward to real agent
        print(f"   {self.name}: Forwarding to real agent...")
        result = self.real_agent.execute(operation, params)
        
        # Cache result for read operations
        if use_cache and operation == "read":
            cache_key = f"{operation}:{str(params)}"
            self.put_in_cache(cache_key, result)
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get proxy statistics."""
        total_requests = len(self.access_log)
        denied_requests = sum(1 for req in self.access_log if not req.allowed)
        cache_entries = len(self.cache)
        total_cache_hits = sum(entry.hits for entry in self.cache.values())
        
        return {
            "total_requests": total_requests,
            "denied_requests": denied_requests,
            "cache_entries": cache_entries,
            "total_cache_hits": total_cache_hits,
            "real_agent_calls": self.real_agent.operation_count
        }


class ProxyAgentPattern:
    """
    Proxy Agent Pattern - Controlled access intermediary.
    
    Proxy agents control access to real agents providing caching,
    access control, logging, and lazy initialization.
    """
    
    def __init__(self):
        self.proxies: Dict[str, ProxyAgent] = {}
    
    def register_proxy(self, proxy: ProxyAgent):
        """Register proxy agent."""
        self.proxies[proxy.name] = proxy
    
    def run(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute proxy scenarios."""
        print("=== Proxy Agent Pattern Demo ===\n")
        
        for scenario in scenarios:
            print(f"\nScenario: {scenario.get('description', 'Unknown')}")
            
            proxy_name = scenario.get("proxy")
            if proxy_name not in self.proxies:
                continue
            
            proxy = self.proxies[proxy_name]
            user = scenario.get("user", "anonymous")
            user_level = AccessLevel(scenario.get("access_level", "public"))
            operation = scenario.get("operation")
            params = scenario.get("params", {})
            use_cache = scenario.get("use_cache", True)
            
            result = proxy.execute(user, user_level, operation, params, use_cache)
            
            if result:
                print(f"   Result: {result[:80]}...")
        
        return {
            "pattern": "ProxyAgent",
            "total_proxies": len(self.proxies),
            "scenarios": len(scenarios)
        }


# Example usage
if __name__ == "__main__":
    print("=== Proxy Agent Pattern Demo ===\n")
    
    # Create pattern
    pattern = ProxyAgentPattern()
    
    # Create real agent
    print("1. Creating real agent (not initialized yet)...")
    real_agent = RealAgent("DatabaseAgent")
    
    # Create proxy
    print("\n2. Creating proxy agent...")
    proxy = ProxyAgent("DatabaseProxy", real_agent)
    pattern.register_proxy(proxy)
    
    # Test scenarios
    print("\n3. Executing operations through proxy...")
    
    scenarios = [
        {
            "description": "Public read (should be cached)",
            "proxy": "DatabaseProxy",
            "user": "alice",
            "access_level": "public",
            "operation": "read",
            "params": {"id": "user_123"}
        },
        {
            "description": "Same read (cache hit expected)",
            "proxy": "DatabaseProxy",
            "user": "bob",
            "access_level": "public",
            "operation": "read",
            "params": {"id": "user_123"}
        },
        {
            "description": "Write operation (restricted)",
            "proxy": "DatabaseProxy",
            "user": "alice",
            "access_level": "public",
            "operation": "write",
            "params": {"id": "user_456", "data": {"name": "Alice"}}
        },
        {
            "description": "Write with restricted access",
            "proxy": "DatabaseProxy",
            "user": "admin",
            "access_level": "restricted",
            "operation": "write",
            "params": {"id": "user_456", "data": {"name": "Alice"}}
        },
        {
            "description": "Delete operation (admin only)",
            "proxy": "DatabaseProxy",
            "user": "admin",
            "access_level": "admin",
            "operation": "delete",
            "params": {"id": "user_789"}
        }
    ]
    
    summary = pattern.run(scenarios)
    
    print(f"\n4. Summary:")
    print(f"   Total Proxies: {summary['total_proxies']}")
    print(f"   Scenarios Executed: {summary['scenarios']}")
    
    print("\n5. Proxy Statistics:")
    stats = proxy.get_statistics()
    print(f"   Total Requests: {stats['total_requests']}")
    print(f"   Denied Requests: {stats['denied_requests']}")
    print(f"   Cache Entries: {stats['cache_entries']}")
    print(f"   Cache Hits: {stats['total_cache_hits']}")
    print(f"   Real Agent Calls: {stats['real_agent_calls']}")
    
    print("\n6. Access Log:")
    for req in proxy.access_log[-5:]:  # Last 5 requests
        status = "✓" if req.allowed else "✗"
        print(f"   {status} {req.user} ({req.access_level.value}): {req.operation}")
    
    print("\n✓ Proxy agent successfully controlled access and caching!")
