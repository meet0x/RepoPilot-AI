"""
RepoPilot AI - Unit Tests

PyTest test suite for core functionality.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestConfiguration:
    """Tests for configuration module."""
    
    def test_config_imports(self):
        """Test that configuration modules can be imported."""
        from config.settings import AppConfig, OpenRouterConfig, RAGConfig
        
        assert AppConfig is not None
        assert OpenRouterConfig is not None
        assert RAGConfig is not None
    
    def test_supported_extensions(self):
        """Test that supported extensions are defined."""
        from config.settings import AppConfig
        
        assert ".py" in AppConfig.SUPPORTED_EXTENSIONS
        assert ".js" in AppConfig.SUPPORTED_EXTENSIONS
        assert ".cpp" in AppConfig.SUPPORTED_EXTENSIONS
    
    def test_ignore_patterns(self):
        """Test that ignore patterns are defined."""
        from config.settings import AppConfig
        
        assert "node_modules" in AppConfig.IGNORE_PATTERNS
        assert "__pycache__" in AppConfig.IGNORE_PATTERNS


class TestFileParser:
    """Tests for file parser module."""
    
    def test_parser_imports(self):
        """Test that parser can be imported."""
        from backend.indexer.file_parser import FileParser, parse_file
        
        assert FileParser is not None
        assert parse_file is not None
    
    def test_language_patterns_defined(self):
        """Test that language patterns are defined."""
        from backend.indexer.file_parser import FileParser
        
        parser = FileParser()
        assert "python" in parser.PATTERNS
        assert "javascript" in parser.PATTERNS
        assert "java" in parser.PATTERNS
    
    def test_python_patterns(self):
        """Test Python pattern detection."""
        from backend.indexer.file_parser import FileParser
        
        parser = FileParser()
        patterns = parser.PATTERNS["python"]
        
        assert "import" in patterns
        assert "function" in patterns
        assert "class" in patterns


class TestRepoLoader:
    """Tests for repository loader module."""
    
    def test_loader_imports(self):
        """Test that loader can be imported."""
        from backend.indexer.repo_loader import RepoLoader, load_repository
        
        assert RepoLoader is not None
        assert load_repository is not None
    
    def test_language_detection(self):
        """Test language detection from extensions."""
        from backend.indexer.repo_loader import get_language
        
        assert get_language(".py") == "python"
        assert get_language(".js") == "javascript"
        assert get_language(".ts") == "typescript"
        assert get_language(".cpp") == "cpp"
        assert get_language(".unknown") == "unknown"
    
    def test_should_ignore(self):
        """Test ignore pattern matching."""
        from backend.indexer.repo_loader import should_ignore
        
        assert should_ignore("node_modules/package/index.js")
        assert should_ignore("__pycache__/module.pyc")
        assert should_ignore(".git/config")
        assert not should_ignore("src/main.py")


class TestJSONStore:
    """Tests for JSON storage module."""
    
    def test_store_imports(self):
        """Test that store can be imported."""
        from backend.indexer.json_store import JSONStore, IndexedChunk, get_store
        
        assert JSONStore is not None
        assert IndexedChunk is not None
        assert get_store is not None
    
    def test_indexed_chunk_serialization(self):
        """Test IndexedChunk to_dict and from_dict."""
        from backend.indexer.json_store import IndexedChunk
        
        chunk = IndexedChunk(
            id="test123",
            file_path="src/main.py",
            language="python",
            content="def hello(): pass",
            start_line=1,
            end_line=1,
            chunk_type="function",
            embedding=None,
            metadata={"element_name": "hello"},
        )
        
        chunk_dict = chunk.to_dict()
        assert chunk_dict["id"] == "test123"
        assert chunk_dict["file_path"] == "src/main.py"
        
        restored = IndexedChunk.from_dict(chunk_dict)
        assert restored.id == chunk.id
        assert restored.file_path == chunk.file_path


class TestRAGRetriever:
    """Tests for RAG retriever module."""
    
    def test_retriever_imports(self):
        """Test that retriever can be imported."""
        from backend.rag.retriever import Retriever, RetrievalResult, RetrievalContext
        
        assert Retriever is not None
        assert RetrievalResult is not None
        assert RetrievalContext is not None


class TestQueryProcessor:
    """Tests for query processor module."""
    
    def test_processor_imports(self):
        """Test that processor can be imported."""
        from backend.rag.query_processor import QueryProcessor, QueryPlan, SubQuery
        
        assert QueryProcessor is not None
        assert QueryPlan is not None
        assert SubQuery is not None
    
    def test_query_plan_creation(self):
        """Test QueryPlan creation."""
        from backend.rag.query_processor import QueryPlan, SubQuery
        
        plan = QueryPlan(
            original_query="What is the main function?",
            is_complex=False,
            sub_queries=[],
            reasoning="Simple query",
        )
        
        assert plan.original_query == "What is the main function?"
        assert not plan.is_complex


class TestAgents:
    """Tests for agent modules."""
    
    def test_agent_imports(self):
        """Test that agents can be imported."""
        from agents.base_agent import BaseAgent, AgentResponse
        from agents.qa_agent import QAAgent
        from agents.code_gen_agent import CodeGenAgent
        from agents.test_gen_agent import TestGenAgent
        from agents.explainer_agent import ExplainerAgent
        
        assert BaseAgent is not None
        assert AgentResponse is not None
        assert QAAgent is not None
        assert CodeGenAgent is not None
        assert TestGenAgent is not None
        assert ExplainerAgent is not None
    
    def test_agent_response_serialization(self):
        """Test AgentResponse to_dict."""
        from agents.base_agent import AgentResponse
        
        response = AgentResponse(
            success=True,
            content="Test response",
            citations=["file.py:L1-10"],
            confidence="high",
        )
        
        response_dict = response.to_dict()
        assert response_dict["success"] is True
        assert response_dict["content"] == "Test response"
        assert response_dict["confidence"] == "high"


class TestGroundingChecker:
    """Tests for grounding checker module."""
    
    def test_checker_imports(self):
        """Test that grounding checker can be imported."""
        from backend.safety.grounding_checker import GroundingChecker, check_grounding
        
        assert GroundingChecker is not None
        assert check_grounding is not None
    
    def test_uncertainty_patterns(self):
        """Test uncertainty pattern detection."""
        from backend.safety.grounding_checker import GroundingChecker
        
        checker = GroundingChecker()
        
        # Test with uncertainty
        result = checker._detect_uncertainty("I think this might be the main function")
        assert result["count"] >= 2
        
        # Test without uncertainty
        result = checker._detect_uncertainty("This is the main function in file.py")
        assert result["count"] == 0


class TestPatternAnalyzer:
    """Tests for pattern analyzer module."""
    
    def test_analyzer_imports(self):
        """Test that pattern analyzer can be imported."""
        from backend.safety.pattern_analyzer import PatternAnalyzer, analyze_patterns
        
        assert PatternAnalyzer is not None
        assert analyze_patterns is not None
    
    def test_convention_detection(self):
        """Test naming convention detection."""
        from backend.safety.pattern_analyzer import PatternAnalyzer
        
        # Create mock analyzer
        class MockAnalyzer(PatternAnalyzer):
            def __init__(self):
                pass  # Skip initialization
        
        analyzer = MockAnalyzer()
        
        assert analyzer._detect_convention("my_function_name") == "snake_case"
        assert analyzer._detect_convention("MyClassName") == "PascalCase"
        assert analyzer._detect_convention("myVariableName") == "camelCase"
        assert analyzer._detect_convention("CONSTANT_VALUE") == "SCREAMING_SNAKE_CASE"


class TestMLModels:
    """Tests for ML model modules."""
    
    def test_llm_client_imports(self):
        """Test that LLM client can be imported."""
        from ml_models.llm_client import LLMClient, get_llm_client
        
        assert LLMClient is not None
        assert get_llm_client is not None
    
    def test_embedding_model_imports(self):
        """Test that embedding model can be imported."""
        from ml_models.embedding_model import EmbeddingModel, get_embedding_model
        
        assert EmbeddingModel is not None
        assert get_embedding_model is not None


# Integration test placeholder
class TestIntegration:
    """Integration tests (require indexed repository)."""
    
    @pytest.mark.skip(reason="Requires indexed repository")
    def test_full_qa_flow(self):
        """Test complete Q&A flow."""
        pass
    
    @pytest.mark.skip(reason="Requires indexed repository")
    def test_full_code_gen_flow(self):
        """Test complete code generation flow."""
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
