"""
RepoPilot AI - Advanced Features Tests
Tests for the 6 advanced RAG features.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


# ============================================
# Pattern Analyzer Tests
# ============================================

class TestPatternAnalyzer:
    """Tests for the pattern analyzer module."""
    
    def test_import(self):
        """Test pattern analyzer can be imported."""
        from backend.pattern_analyzer import PatternAnalyzer, get_pattern_analyzer
        analyzer = get_pattern_analyzer()
        assert analyzer is not None
    
    def test_detect_snake_case(self):
        """Test snake_case detection."""
        from backend.pattern_analyzer import PatternAnalyzer
        
        analyzer = PatternAnalyzer()
        assert analyzer._detect_convention("my_function") == "snake_case"
        assert analyzer._detect_convention("get_data") == "snake_case"
    
    def test_detect_camel_case(self):
        """Test camelCase detection."""
        from backend.pattern_analyzer import PatternAnalyzer
        
        analyzer = PatternAnalyzer()
        assert analyzer._detect_convention("myFunction") == "camelCase"
        assert analyzer._detect_convention("getData") == "camelCase"
    
    def test_detect_pascal_case(self):
        """Test PascalCase detection."""
        from backend.pattern_analyzer import PatternAnalyzer
        
        analyzer = PatternAnalyzer()
        assert analyzer._detect_convention("MyClass") == "PascalCase"
        assert analyzer._detect_convention("UserRepository") == "PascalCase"
    
    def test_detect_screaming_snake(self):
        """Test SCREAMING_SNAKE_CASE detection."""
        from backend.pattern_analyzer import PatternAnalyzer
        
        analyzer = PatternAnalyzer()
        assert analyzer._detect_convention("MAX_VALUE") == "SCREAMING_SNAKE_CASE"
        assert analyzer._detect_convention("API_KEY") == "SCREAMING_SNAKE_CASE"
    
    def test_analyze_patterns_empty(self):
        """Test pattern analysis with no chunks."""
        from backend.pattern_analyzer import PatternAnalyzer
        
        analyzer = PatternAnalyzer()
        result = analyzer.analyze_patterns([])
        
        assert result.consistency_score == 0.5
        assert result.dominant_convention is None


# ============================================
# Advanced Features Tests
# ============================================

class TestAdvancedFeatures:
    """Tests for the advanced features module."""
    
    def test_import(self):
        """Test advanced features can be imported."""
        from backend.advanced_features import (
            AdvancedFeatures, 
            get_advanced_features,
            FeatureType,
            DecomposedQuery,
            CodeGenResult,
            TestGenResult,
            SafetyCheck,
        )
        assert FeatureType.REPO_QA.value == "repo_qa"
        assert FeatureType.QUERY_DECOMPOSITION.value == "query_decomposition"
    
    def test_dataclasses(self):
        """Test dataclass creation."""
        from backend.advanced_features import (
            DecomposedQuery,
            CodeGenResult,
            TestGenResult,
            SafetyCheck,
        )
        from backend.rag_engine import Confidence
        
        # DecomposedQuery
        dq = DecomposedQuery(
            original_query="test",
            sub_queries=[],
            synthesis="result",
            confidence=Confidence.HIGH,
            processing_steps=[]
        )
        assert dq.original_query == "test"
        
        # CodeGenResult
        cgr = CodeGenResult(
            success=True,
            generated_code="code",
            patterns_followed=["snake_case"],
            alignment_score=0.9,
            warnings=[],
            refusal_reason=None
        )
        assert cgr.success is True
        
        # TestGenResult
        tgr = TestGenResult(
            success=True,
            test_code="test code",
            framework_detected="pytest",
            fixtures_used=[],
            edge_cases_covered=["None handling"],
            warnings=[]
        )
        assert tgr.framework_detected == "pytest"
        
        # SafetyCheck
        sc = SafetyCheck(
            is_safe=True,
            confidence=Confidence.HIGH,
            missing_evidence=[],
            grounding_issues=[],
            recommendations=[],
            should_refuse=False,
            refusal_message=None
        )
        assert sc.is_safe is True


# ============================================
# Theme System Tests
# ============================================

class TestThemeSystem:
    """Tests for the theme system."""
    
    def test_themes_defined(self):
        """Test all themes are defined."""
        from frontend.static.styles import THEMES
        
        assert "dark" in THEMES
        assert "light" in THEMES
        assert "roygbiv" in THEMES
    
    def test_theme_has_required_keys(self):
        """Test each theme has required keys."""
        from frontend.static.styles import THEMES
        
        required_keys = [
            "name", "icon", "bg_primary", "bg_secondary",
            "accent_primary", "gradient_primary"
        ]
        
        for theme_name, theme_data in THEMES.items():
            for key in required_keys:
                assert key in theme_data, f"Theme '{theme_name}' missing key '{key}'"
    
    def test_roygbiv_rainbow_gradient(self):
        """Test ROYGBIV theme has rainbow gradient."""
        from frontend.static.styles import THEMES
        
        roygbiv = THEMES["roygbiv"]
        gradient = roygbiv["gradient_primary"]
        
        # Should contain all rainbow colors
        assert "#ff0000" in gradient  # Red
        assert "#ff7f00" in gradient  # Orange
        assert "#ffff00" in gradient  # Yellow
        assert "#00ff00" in gradient  # Green
        assert "#0000ff" in gradient  # Blue
        assert "#4b0082" in gradient  # Indigo
        assert "#9400d3" in gradient  # Violet
    
    def test_get_theme_css(self):
        """Test CSS generation for themes."""
        from frontend.static.styles import get_theme_css
        
        for theme in ["dark", "light", "roygbiv"]:
            css = get_theme_css(theme)
            assert "<style>" in css
            assert "</style>" in css
            assert "--bg-primary" in css
    
    def test_get_theme_icon(self):
        """Test theme icon retrieval."""
        from frontend.static.styles import get_theme_icon
        
        assert get_theme_icon("dark") == "🌙"
        assert get_theme_icon("light") == "☀️"
        assert get_theme_icon("roygbiv") == "🌈"


# ============================================
# Integration Tests
# ============================================

class TestIntegration:
    """Integration tests for advanced features."""
    
    @pytest.fixture
    def mock_rag_engine(self):
        """Create mock RAG engine."""
        with patch('backend.advanced_features.get_rag_engine') as mock:
            engine = MagicMock()
            engine.decompose_query.return_value = []
            engine.retrieve_context.return_value = []
            mock.return_value = engine
            yield engine
    
    @pytest.fixture
    def mock_indexer(self):
        """Create mock indexer."""
        with patch('backend.advanced_features.get_indexer') as mock:
            indexer = MagicMock()
            indexer.get_chunks.return_value = []
            indexer.search_chunks.return_value = []
            mock.return_value = indexer
            yield indexer
    
    def test_safety_check_no_sources(self, mock_rag_engine, mock_indexer):
        """Test safety check with no sources returns refusal."""
        from backend.advanced_features import AdvancedFeatures
        from backend.rag_engine import Confidence
        
        # Ensure fresh instance
        features = AdvancedFeatures()
        features.rag_engine = mock_rag_engine
        features.indexer = mock_indexer
        
        result = features.check_safety("test_repo", "nonexistent query")
        
        assert result.should_refuse is True
        assert result.confidence == Confidence.NONE


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
