"""
RepoPilot AI - Pattern Analyzer
Analyzes repository patterns for consistency checking.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class NamingConvention(Enum):
    """Naming convention types."""
    SNAKE_CASE = "snake_case"
    CAMEL_CASE = "camelCase"
    PASCAL_CASE = "PascalCase"
    SCREAMING_SNAKE = "SCREAMING_SNAKE_CASE"
    KEBAB_CASE = "kebab-case"
    UNKNOWN = "unknown"


@dataclass
class PatternConflict:
    """Represents a detected pattern conflict."""
    pattern_type: str
    conflicting_items: List[str]
    locations: List[str]
    recommendation: str
    severity: str  # low, medium, high


@dataclass
class PatternAnalysis:
    """Complete pattern analysis result."""
    naming_conventions: Dict[str, int]
    dominant_convention: Optional[NamingConvention]
    file_structure_patterns: List[str]
    import_patterns: List[str]
    helper_patterns: List[str]
    conflicts: List[PatternConflict]
    consistency_score: float  # 0.0 to 1.0
    recommendations: List[str]


class PatternAnalyzer:
    """
    Analyzes repository code patterns.
    
    Detects:
    - Naming conventions (snake_case, camelCase, PascalCase)
    - File layout patterns
    - Helper/utility reuse patterns
    - Import style patterns
    - Inconsistencies and conflicts
    """
    
    def __init__(self):
        pass
    
    def analyze_patterns(
        self,
        chunks: List[any],
        focus_area: Optional[str] = None
    ) -> PatternAnalysis:
        """
        Analyze patterns in repository chunks.
        
        Args:
            chunks: List of CodeChunk objects
            focus_area: Optional focus (e.g., "naming", "structure")
            
        Returns:
            PatternAnalysis with findings
        """
        # Analyze naming conventions
        naming_stats = {}
        all_names = []
        
        for chunk in chunks:
            if hasattr(chunk, 'name') and chunk.name:
                convention = self._detect_convention(chunk.name)
                naming_stats[convention] = naming_stats.get(convention, 0) + 1
                all_names.append((chunk.name, convention, chunk.file_path))
        
        # Find dominant convention
        dominant = None
        if naming_stats:
            dominant_key = max(naming_stats, key=naming_stats.get)
            dominant = NamingConvention(dominant_key)
        
        # Detect file structure patterns
        file_patterns = self._analyze_file_structure(chunks)
        
        # Detect import patterns
        import_patterns = self._analyze_imports(chunks)
        
        # Detect helper/utility patterns
        helper_patterns = self._analyze_helpers(chunks)
        
        # Find conflicts
        conflicts = self._find_conflicts(
            all_names, naming_stats, file_patterns, chunks
        )
        
        # Calculate consistency score
        consistency = self._calculate_consistency(naming_stats, conflicts)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            naming_stats, conflicts, dominant
        )
        
        return PatternAnalysis(
            naming_conventions=naming_stats,
            dominant_convention=dominant,
            file_structure_patterns=file_patterns,
            import_patterns=import_patterns,
            helper_patterns=helper_patterns,
            conflicts=conflicts,
            consistency_score=consistency,
            recommendations=recommendations,
        )
    
    def _detect_convention(self, name: str) -> str:
        """Detect naming convention of a string."""
        if not name or len(name) < 2:
            return NamingConvention.UNKNOWN.value
        
        # SCREAMING_SNAKE_CASE
        if re.match(r'^[A-Z][A-Z0-9_]*$', name):
            return NamingConvention.SCREAMING_SNAKE.value
        
        # snake_case
        if re.match(r'^[a-z][a-z0-9_]*$', name):
            return NamingConvention.SNAKE_CASE.value
        
        # PascalCase
        if re.match(r'^[A-Z][a-zA-Z0-9]*$', name) and not name.isupper():
            return NamingConvention.PASCAL_CASE.value
        
        # camelCase
        if re.match(r'^[a-z][a-zA-Z0-9]*$', name):
            return NamingConvention.CAMEL_CASE.value
        
        # kebab-case
        if re.match(r'^[a-z][a-z0-9-]*$', name):
            return NamingConvention.KEBAB_CASE.value
        
        return NamingConvention.UNKNOWN.value
    
    def _analyze_file_structure(self, chunks: List[any]) -> List[str]:
        """Analyze file organization patterns."""
        patterns = []
        
        # Extract directory patterns
        dirs = set()
        for chunk in chunks:
            if hasattr(chunk, 'file_path'):
                parts = chunk.file_path.split('/')
                if len(parts) > 1:
                    dirs.add(parts[0])
        
        # Common patterns
        if 'src' in dirs or 'lib' in dirs:
            patterns.append("Source code in src/ or lib/ directory")
        if 'tests' in dirs or 'test' in dirs:
            patterns.append("Tests in dedicated tests/ directory")
        if 'utils' in dirs or 'helpers' in dirs:
            patterns.append("Utilities in utils/ or helpers/")
        if 'components' in dirs:
            patterns.append("Component-based structure")
        if 'pages' in dirs or 'routes' in dirs:
            patterns.append("Page/route based organization")
        
        return patterns
    
    def _analyze_imports(self, chunks: List[any]) -> List[str]:
        """Analyze import style patterns."""
        patterns = []
        
        absolute_imports = 0
        relative_imports = 0
        
        for chunk in chunks:
            if hasattr(chunk, 'imports'):
                for imp in chunk.imports:
                    if imp.startswith('from .') or imp.startswith('import .'):
                        relative_imports += 1
                    else:
                        absolute_imports += 1
        
        if absolute_imports > relative_imports * 2:
            patterns.append("Prefers absolute imports")
        elif relative_imports > absolute_imports * 2:
            patterns.append("Prefers relative imports")
        else:
            patterns.append("Mixed import styles")
        
        return patterns
    
    def _analyze_helpers(self, chunks: List[any]) -> List[str]:
        """Analyze helper/utility patterns."""
        patterns = []
        
        helper_files = []
        for chunk in chunks:
            path = getattr(chunk, 'file_path', '')
            if 'util' in path.lower() or 'helper' in path.lower():
                helper_files.append(path)
        
        if helper_files:
            patterns.append(f"Helper files: {', '.join(helper_files[:3])}")
        
        # Check for common utility functions
        util_functions = []
        for chunk in chunks:
            name = getattr(chunk, 'name', '')
            if name.startswith('get_') or name.startswith('create_') or name.startswith('format_'):
                util_functions.append(name)
        
        if util_functions:
            patterns.append(f"Utility function pattern: {util_functions[0]}")
        
        return patterns
    
    def _find_conflicts(
        self,
        all_names: List[Tuple[str, str, str]],
        naming_stats: Dict[str, int],
        file_patterns: List[str],
        chunks: List[any]
    ) -> List[PatternConflict]:
        """Find pattern conflicts in the codebase."""
        conflicts = []
        
        # Check naming convention conflicts
        if len(naming_stats) > 2:
            # Multiple conventions detected
            minor_conventions = [
                k for k, v in naming_stats.items() 
                if v < max(naming_stats.values()) * 0.3
            ]
            
            if minor_conventions:
                conflicting = [
                    name for name, conv, _ in all_names 
                    if conv in minor_conventions
                ][:5]
                
                locations = [
                    path for name, conv, path in all_names 
                    if conv in minor_conventions
                ][:5]
                
                conflicts.append(PatternConflict(
                    pattern_type="naming_convention",
                    conflicting_items=conflicting,
                    locations=locations,
                    recommendation="Consider standardizing to the dominant naming convention",
                    severity="medium"
                ))
        
        # Check for inconsistent function naming
        function_chunks = [c for c in chunks if getattr(c, 'chunk_type', '') == 'function']
        func_conventions = {}
        for chunk in function_chunks:
            conv = self._detect_convention(chunk.name)
            func_conventions[conv] = func_conventions.get(conv, 0) + 1
        
        if len(func_conventions) > 2:
            conflicts.append(PatternConflict(
                pattern_type="function_naming",
                conflicting_items=list(func_conventions.keys()),
                locations=["Multiple files"],
                recommendation="Functions should follow a consistent naming style",
                severity="low"
            ))
        
        return conflicts
    
    def _calculate_consistency(
        self,
        naming_stats: Dict[str, int],
        conflicts: List[PatternConflict]
    ) -> float:
        """Calculate overall consistency score."""
        if not naming_stats:
            return 0.5
        
        total = sum(naming_stats.values())
        if total == 0:
            return 0.5
        
        # Dominant convention percentage
        max_count = max(naming_stats.values())
        naming_consistency = max_count / total
        
        # Penalize for conflicts
        conflict_penalty = len(conflicts) * 0.1
        
        score = max(0.0, min(1.0, naming_consistency - conflict_penalty))
        return round(score, 2)
    
    def _generate_recommendations(
        self,
        naming_stats: Dict[str, int],
        conflicts: List[PatternConflict],
        dominant: Optional[NamingConvention]
    ) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []
        
        if dominant:
            recommendations.append(
                f"Repository primarily uses {dominant.value} naming convention"
            )
        
        for conflict in conflicts:
            if conflict.severity in ['medium', 'high']:
                recommendations.append(conflict.recommendation)
        
        if len(naming_stats) > 3:
            recommendations.append(
                "Consider establishing a style guide to reduce convention mixing"
            )
        
        return recommendations


# Singleton
_pattern_analyzer: Optional[PatternAnalyzer] = None


def get_pattern_analyzer() -> PatternAnalyzer:
    """Get or create the pattern analyzer instance."""
    global _pattern_analyzer
    if _pattern_analyzer is None:
        _pattern_analyzer = PatternAnalyzer()
    return _pattern_analyzer


def analyze_patterns(chunks: List[any], focus: str = None) -> PatternAnalysis:
    """Convenience function to analyze patterns."""
    return get_pattern_analyzer().analyze_patterns(chunks, focus)
