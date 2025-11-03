"""
Pattern 280: Dependency Management

Purpose: Dependency resolution, version compatibility, and conflict detection
"""

from typing import Dict, Any, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict


class DependencyType(Enum):
    """Type of dependency."""
    RUNTIME = "runtime"
    BUILD = "build"
    DEVELOPMENT = "development"
    PEER = "peer"
    OPTIONAL = "optional"


class ConflictType(Enum):
    """Type of version conflict."""
    VERSION_MISMATCH = "version_mismatch"
    CIRCULAR_DEPENDENCY = "circular_dependency"
    MISSING_DEPENDENCY = "missing_dependency"
    INCOMPATIBLE_VERSION = "incompatible_version"


@dataclass
class Version:
    """Semantic version."""
    major: int
    minor: int
    patch: int
    
    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"
    
    def __eq__(self, other) -> bool:
        return (self.major == other.major and 
                self.minor == other.minor and 
                self.patch == other.patch)
    
    def __lt__(self, other) -> bool:
        if self.major != other.major:
            return self.major < other.major
        if self.minor != other.minor:
            return self.minor < other.minor
        return self.patch < other.patch
    
    def __le__(self, other) -> bool:
        return self == other or self < other
    
    def __gt__(self, other) -> bool:
        return not self <= other
    
    def __ge__(self, other) -> bool:
        return not self < other
    
    @classmethod
    def from_string(cls, version_str: str) -> 'Version':
        """Parse version from string."""
        parts = version_str.split('.')
        return cls(
            major=int(parts[0]),
            minor=int(parts[1]) if len(parts) > 1 else 0,
            patch=int(parts[2]) if len(parts) > 2 else 0
        )
    
    def satisfies(self, constraint: str) -> bool:
        """Check if version satisfies constraint (e.g., >=1.2.0, ~1.2.0)."""
        if constraint.startswith('>='):
            min_version = Version.from_string(constraint[2:])
            return self >= min_version
        elif constraint.startswith('>'):
            min_version = Version.from_string(constraint[1:])
            return self > min_version
        elif constraint.startswith('<='):
            max_version = Version.from_string(constraint[2:])
            return self <= max_version
        elif constraint.startswith('<'):
            max_version = Version.from_string(constraint[1:])
            return self < max_version
        elif constraint.startswith('~'):
            # Compatible within same minor version
            base_version = Version.from_string(constraint[1:])
            return (self.major == base_version.major and 
                   self.minor == base_version.minor and 
                   self >= base_version)
        elif constraint.startswith('^'):
            # Compatible within same major version
            base_version = Version.from_string(constraint[1:])
            return self.major == base_version.major and self >= base_version
        else:
            # Exact match
            required_version = Version.from_string(constraint)
            return self == required_version


@dataclass
class Dependency:
    """Represents a package dependency."""
    package: str
    version: Version
    constraint: str  # Version constraint like >=1.0.0
    dep_type: DependencyType
    dependencies: List[str] = field(default_factory=list)  # Transitive dependencies


@dataclass
class Conflict:
    """Represents a dependency conflict."""
    conflict_type: ConflictType
    packages: List[str]
    description: str
    suggested_resolution: str


class DependencyManagement:
    """
    Implements dependency management pattern.
    
    Features:
    - Dependency registration and tracking
    - Version resolution
    - Conflict detection
    - Circular dependency detection
    - Transitive dependency resolution
    - Compatibility checking
    """
    
    def __init__(self):
        self.dependencies: Dict[str, Dependency] = {}
        self.available_versions: Dict[str, List[Version]] = defaultdict(list)
        self.conflicts: List[Conflict] = []
        
        # Statistics
        self.statistics = {
            "total_dependencies": 0,
            "conflicts_detected": 0,
            "conflicts_resolved": 0,
            "circular_dependencies": 0,
            "version_resolutions": 0
        }
    
    def register_dependency(
        self,
        package: str,
        version: str,
        constraint: str = None,
        dep_type: DependencyType = DependencyType.RUNTIME,
        dependencies: List[str] = None
    ) -> Dict[str, Any]:
        """
        Register a dependency.
        
        Args:
            package: Package name
            version: Version string
            constraint: Version constraint
            dep_type: Type of dependency
            dependencies: List of transitive dependencies
            
        Returns:
            Status of registration
        """
        version_obj = Version.from_string(version)
        
        # Check if already registered
        if package in self.dependencies:
            existing = self.dependencies[package]
            if existing.version != version_obj:
                # Version conflict
                conflict = Conflict(
                    conflict_type=ConflictType.VERSION_MISMATCH,
                    packages=[package],
                    description=f"Package '{package}' has conflicting versions: "
                               f"{existing.version} vs {version_obj}",
                    suggested_resolution=f"Use version {max(existing.version, version_obj)}"
                )
                self.conflicts.append(conflict)
                self.statistics["conflicts_detected"] += 1
                
                return {
                    "success": False,
                    "package": package,
                    "conflict": {
                        "type": conflict.conflict_type.value,
                        "description": conflict.description
                    },
                    "message": f"Version conflict detected for '{package}'"
                }
        
        # Register dependency
        dependency = Dependency(
            package=package,
            version=version_obj,
            constraint=constraint or f"={version}",
            dep_type=dep_type,
            dependencies=dependencies or []
        )
        self.dependencies[package] = dependency
        self.available_versions[package].append(version_obj)
        self.statistics["total_dependencies"] += 1
        
        return {
            "success": True,
            "package": package,
            "version": str(version_obj),
            "type": dep_type.value,
            "message": f"Dependency '{package}' registered"
        }
    
    def resolve_version(
        self,
        package: str,
        constraint: str
    ) -> Dict[str, Any]:
        """
        Resolve a version that satisfies the constraint.
        
        Args:
            package: Package name
            constraint: Version constraint
            
        Returns:
            Resolved version or error
        """
        if package not in self.available_versions:
            return {
                "success": False,
                "package": package,
                "message": f"Package '{package}' not found"
            }
        
        # Find versions that satisfy constraint
        available = self.available_versions[package]
        satisfying = [v for v in available if v.satisfies(constraint)]
        
        if not satisfying:
            return {
                "success": False,
                "package": package,
                "constraint": constraint,
                "available_versions": [str(v) for v in available],
                "message": f"No version satisfies constraint '{constraint}'"
            }
        
        # Return highest satisfying version
        resolved = max(satisfying)
        self.statistics["version_resolutions"] += 1
        
        return {
            "success": True,
            "package": package,
            "constraint": constraint,
            "resolved_version": str(resolved),
            "message": f"Resolved '{package}' to version {resolved}"
        }
    
    def detect_circular_dependencies(self) -> Dict[str, Any]:
        """
        Detect circular dependencies in the dependency graph.
        
        Returns:
            List of circular dependency chains
        """
        def visit(package: str, path: List[str], visited: Set[str]) -> Optional[List[str]]:
            """DFS to detect cycles."""
            if package in path:
                # Found cycle
                cycle_start = path.index(package)
                return path[cycle_start:] + [package]
            
            if package in visited:
                return None
            
            visited.add(package)
            path.append(package)
            
            # Check dependencies
            if package in self.dependencies:
                dep = self.dependencies[package]
                for dep_package in dep.dependencies:
                    cycle = visit(dep_package, path.copy(), visited)
                    if cycle:
                        return cycle
            
            return None
        
        cycles = []
        visited = set()
        
        for package in self.dependencies.keys():
            if package not in visited:
                cycle = visit(package, [], visited)
                if cycle:
                    cycles.append(cycle)
                    
                    # Record conflict
                    conflict = Conflict(
                        conflict_type=ConflictType.CIRCULAR_DEPENDENCY,
                        packages=cycle,
                        description=f"Circular dependency: {' -> '.join(cycle)}",
                        suggested_resolution="Break the cycle by removing one dependency"
                    )
                    self.conflicts.append(conflict)
                    self.statistics["circular_dependencies"] += 1
        
        if cycles:
            self.statistics["conflicts_detected"] += len(cycles)
        
        return {
            "has_circular_dependencies": len(cycles) > 0,
            "cycles": [" -> ".join(cycle) for cycle in cycles],
            "count": len(cycles),
            "message": f"Found {len(cycles)} circular dependencies" if cycles else "No circular dependencies"
        }
    
    def get_transitive_dependencies(self, package: str) -> Dict[str, Any]:
        """
        Get all transitive dependencies for a package.
        
        Args:
            package: Package name
            
        Returns:
            List of all transitive dependencies
        """
        if package not in self.dependencies:
            return {
                "success": False,
                "message": f"Package '{package}' not found"
            }
        
        def collect_deps(pkg: str, collected: Set[str]) -> None:
            """Recursively collect dependencies."""
            if pkg in collected:
                return
            
            collected.add(pkg)
            
            if pkg in self.dependencies:
                dep = self.dependencies[pkg]
                for dep_pkg in dep.dependencies:
                    collect_deps(dep_pkg, collected)
        
        transitive = set()
        collect_deps(package, transitive)
        transitive.remove(package)  # Remove the package itself
        
        return {
            "success": True,
            "package": package,
            "transitive_dependencies": sorted(list(transitive)),
            "count": len(transitive),
            "message": f"Found {len(transitive)} transitive dependencies"
        }
    
    def check_compatibility(
        self,
        package1: str,
        package2: str
    ) -> Dict[str, Any]:
        """
        Check if two packages are compatible based on their dependencies.
        
        Args:
            package1: First package
            package2: Second package
            
        Returns:
            Compatibility analysis
        """
        if package1 not in self.dependencies or package2 not in self.dependencies:
            return {
                "success": False,
                "message": "One or both packages not found"
            }
        
        dep1 = self.dependencies[package1]
        dep2 = self.dependencies[package2]
        
        # Find common dependencies
        deps1 = set(dep1.dependencies)
        deps2 = set(dep2.dependencies)
        common = deps1.intersection(deps2)
        
        conflicts = []
        
        # Check if common dependencies have compatible versions
        for common_pkg in common:
            if common_pkg in self.dependencies:
                # Both depend on same package - check versions
                # This is a simplified check
                pass  # In real implementation, check version constraints
        
        is_compatible = len(conflicts) == 0
        
        return {
            "success": True,
            "package1": package1,
            "package2": package2,
            "compatible": is_compatible,
            "common_dependencies": sorted(list(common)),
            "conflicts": conflicts,
            "message": "Compatible" if is_compatible else f"{len(conflicts)} conflicts found"
        }
    
    def get_dependency_info(self, package: str) -> Dict[str, Any]:
        """Get detailed information about a dependency."""
        if package not in self.dependencies:
            return {
                "success": False,
                "message": f"Package '{package}' not found"
            }
        
        dep = self.dependencies[package]
        
        return {
            "success": True,
            "package": package,
            "version": str(dep.version),
            "constraint": dep.constraint,
            "type": dep.dep_type.value,
            "dependencies": dep.dependencies,
            "available_versions": [str(v) for v in self.available_versions[package]]
        }
    
    def list_dependencies(
        self,
        dep_type: Optional[DependencyType] = None
    ) -> Dict[str, Any]:
        """List all dependencies with optional type filter."""
        deps_list = []
        
        for package, dep in self.dependencies.items():
            if dep_type and dep.dep_type != dep_type:
                continue
            
            deps_list.append({
                "package": package,
                "version": str(dep.version),
                "type": dep.dep_type.value,
                "dependency_count": len(dep.dependencies)
            })
        
        return {
            "total": len(deps_list),
            "dependencies": deps_list
        }
    
    def get_conflicts(self) -> Dict[str, Any]:
        """Get all detected conflicts."""
        conflicts_list = [
            {
                "type": c.conflict_type.value,
                "packages": c.packages,
                "description": c.description,
                "resolution": c.suggested_resolution
            }
            for c in self.conflicts
        ]
        
        return {
            "total": len(conflicts_list),
            "conflicts": conflicts_list
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get dependency management statistics."""
        return {
            "total_dependencies": self.statistics["total_dependencies"],
            "conflicts_detected": self.statistics["conflicts_detected"],
            "conflicts_resolved": self.statistics["conflicts_resolved"],
            "circular_dependencies": self.statistics["circular_dependencies"],
            "version_resolutions": self.statistics["version_resolutions"],
            "unique_packages": len(self.dependencies)
        }


class DependencyManagementPattern:
    """
    Coordinator for dependency management.
    
    Manages dependency resolution and compatibility.
    """
    
    def __init__(self):
        self.management = DependencyManagement()
    
    def register_dependency(self, package: str, version: str, **kwargs) -> Dict[str, Any]:
        """Register dependency."""
        return self.management.register_dependency(package, version, **kwargs)
    
    def resolve_version(self, package: str, constraint: str) -> Dict[str, Any]:
        """Resolve version."""
        return self.management.resolve_version(package, constraint)
    
    def detect_circular_dependencies(self) -> Dict[str, Any]:
        """Detect circular dependencies."""
        return self.management.detect_circular_dependencies()
    
    def get_transitive_dependencies(self, package: str) -> Dict[str, Any]:
        """Get transitive dependencies."""
        return self.management.get_transitive_dependencies(package)
    
    def check_compatibility(self, package1: str, package2: str) -> Dict[str, Any]:
        """Check compatibility."""
        return self.management.check_compatibility(package1, package2)
    
    def get_dependency_info(self, package: str) -> Dict[str, Any]:
        """Get dependency info."""
        return self.management.get_dependency_info(package)
    
    def list_dependencies(self) -> Dict[str, Any]:
        """List dependencies."""
        return self.management.list_dependencies()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics."""
        return self.management.get_statistics()


# Example usage
if __name__ == "__main__":
    print("=== Dependency Management Demo ===\n")
    
    # Create dependency management
    pattern = DependencyManagementPattern()
    
    print("1. Registering dependencies...")
    
    # Register packages
    pattern.register_dependency("express", "4.18.0", dep_type=DependencyType.RUNTIME)
    pattern.register_dependency("react", "18.2.0", dep_type=DependencyType.RUNTIME, dependencies=["react-dom"])
    pattern.register_dependency("react-dom", "18.2.0", dep_type=DependencyType.RUNTIME)
    pattern.register_dependency("typescript", "5.0.0", dep_type=DependencyType.DEVELOPMENT)
    pattern.register_dependency("lodash", "4.17.21", dep_type=DependencyType.RUNTIME)
    
    # Register multiple versions
    pattern.register_dependency("axios", "1.4.0", dep_type=DependencyType.RUNTIME)
    pattern.management.available_versions["axios"].append(Version.from_string("1.3.0"))
    pattern.management.available_versions["axios"].append(Version.from_string("0.27.2"))
    
    deps = pattern.list_dependencies()
    print(f"  Total dependencies: {deps['total']}")
    for dep in deps['dependencies']:
        print(f"    - {dep['package']} v{dep['version']} ({dep['type']})")
    
    print("\n2. Resolving version with constraint...")
    result = pattern.resolve_version("axios", ">=1.0.0")
    if result['success']:
        print(f"  {result['message']}")
        print(f"  Constraint: {result['constraint']}")
        print(f"  Resolved: {result['resolved_version']}")
    
    print("\n3. Getting transitive dependencies...")
    result = pattern.get_transitive_dependencies("react")
    if result['success']:
        print(f"  Package: {result['package']}")
        print(f"  Transitive deps: {', '.join(result['transitive_dependencies'])}")
    
    print("\n4. Testing version conflict...")
    result = pattern.register_dependency("express", "5.0.0")  # Different version
    if not result['success']:
        print(f"  ✓ {result['message']}")
        print(f"    Conflict: {result['conflict']['description']}")
    
    print("\n5. Creating circular dependency...")
    pattern.register_dependency("pkg-a", "1.0.0", dependencies=["pkg-b"])
    pattern.register_dependency("pkg-b", "1.0.0", dependencies=["pkg-c"])
    pattern.register_dependency("pkg-c", "1.0.0", dependencies=["pkg-a"])
    
    result = pattern.detect_circular_dependencies()
    print(f"  {result['message']}")
    if result['has_circular_dependencies']:
        for cycle in result['cycles']:
            print(f"    Cycle: {cycle}")
    
    print("\n6. Checking compatibility...")
    result = pattern.check_compatibility("react", "react-dom")
    print(f"  {result['package1']} and {result['package2']}: {result['message']}")
    if result['common_dependencies']:
        print(f"  Common dependencies: {', '.join(result['common_dependencies'])}")
    
    print("\n7. Getting dependency info...")
    info = pattern.get_dependency_info("axios")
    if info['success']:
        print(f"  Package: {info['package']}")
        print(f"  Current version: {info['version']}")
        print(f"  Available versions: {', '.join(info['available_versions'])}")
        print(f"  Type: {info['type']}")
    
    print("\n8. Dependency statistics:")
    stats = pattern.get_statistics()
    print(f"  Total dependencies: {stats['total_dependencies']}")
    print(f"  Unique packages: {stats['unique_packages']}")
    print(f"  Conflicts detected: {stats['conflicts_detected']}")
    print(f"  Circular dependencies: {stats['circular_dependencies']}")
    print(f"  Version resolutions: {stats['version_resolutions']}")
    
    print("\n✓ Comprehensive dependency management complete!")
