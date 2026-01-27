"""
RepoPilot AI - Test Generation Agent

Generates PyTest tests aligned with repository testing patterns.
Only generates tests when explicitly requested and based on existing test patterns.
"""

from typing import Optional, List, Dict
import re

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from agents.base_agent import BaseAgent, AgentResponse
from backend.rag.retriever import RetrievalContext


class TestGenAgent(BaseAgent):
    """
    Agent for generating PyTest tests based on repository patterns.
    
    Features:
    - Detects existing test patterns and fixtures
    - Generates tests matching repository style
    - Supports multiple testing frameworks
    - Provides coverage suggestions
    """
    
    name = "Test Generation Agent"
    description = "Generates tests that follow existing repository testing patterns"
    
    def __init__(self, repo_name: str):
        """Initialize Test Generation Agent."""
        super().__init__(repo_name)
    
    def process(
        self,
        request: str,
        target_code: Optional[str] = None,
        target_file: Optional[str] = None,
        **kwargs,
    ) -> AgentResponse:
        """
        Generate tests based on request.
        
        Args:
            request: Description of tests to generate
            target_code: Optional code to test
            target_file: Optional file containing code to test
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse with generated tests
        """
        self.add_to_history("user", request)
        
        # Get existing test patterns
        test_patterns = self._get_test_patterns()
        
        # Get target code context
        code_context = None
        if target_file:
            code_context = self.get_context(
                f"code in {target_file}",
                file_filter=[target_file],
            )
        elif target_code:
            code_context = self.get_context(request)
        
        # Analyze test framework and patterns
        framework = self._detect_framework(test_patterns)
        fixtures = self._detect_fixtures(test_patterns)
        
        # Generate tests
        generated = self._generate_tests(
            request,
            test_patterns,
            code_context,
            framework,
            fixtures,
            target_code,
        )
        
        if not generated["success"]:
            return self.safe_refuse(generated["reason"])
        
        # Build response
        all_citations = test_patterns.citations.copy()
        if code_context:
            all_citations.extend(code_context.citations)
        
        response = AgentResponse(
            success=True,
            content=generated["tests"],
            citations=list(set(all_citations)),
            confidence=generated["confidence"],
            reasoning=generated.get("reasoning"),
            assumptions=[
                f"Using {framework['name']} testing framework",
                f"Test file naming: {framework.get('file_pattern', 'test_*.py')}",
            ] + generated.get("assumptions", []),
            limitations=[
                f"Based on {len(test_patterns.results)} existing test examples",
                "Tests may need adjustment for specific edge cases",
            ],
            warnings=generated.get("warnings", []),
            metadata={
                "framework": framework["name"],
                "fixtures_available": list(fixtures.keys()),
                "explanation": generated.get("explanation", ""),
            },
        )
        
        self.add_to_history("assistant", generated["tests"])
        
        return response
    
    def _get_test_patterns(self) -> RetrievalContext:
        """Retrieve existing test patterns from repository."""
        # Search for test files
        test_queries = [
            "test function pytest unittest",
            "def test_ assert fixture",
        ]
        
        all_results = []
        for query in test_queries:
            context = self.get_context(query, top_k=3)
            all_results.extend(context.results)
        
        # Filter to only include test files
        test_results = [
            r for r in all_results
            if "test" in r.chunk.file_path.lower()
        ]
        
        if not test_results:
            # Fall back to any found results if no explicit test files
            test_results = all_results[:5]
        
        # Create context from filtered results
        if test_results:
            context_text = "\n\n---\n\n".join([
                f"### File: {r.chunk.file_path}\n```{r.chunk.language}\n{r.chunk.content}\n```"
                for r in test_results[:5]
            ])
            citations = [r.citation for r in test_results[:5]]
        else:
            context_text = ""
            citations = []
        
        return RetrievalContext(
            results=test_results[:5],
            context_text=context_text,
            citations=citations,
            total_tokens_approx=len(context_text) // 4,
        )
    
    def _detect_framework(self, context: RetrievalContext) -> Dict:
        """Detect the testing framework used in the repository."""
        framework = {
            "name": "pytest",  # Default
            "file_pattern": "test_*.py",
            "imports": ["pytest"],
        }
        
        for result in context.results:
            content = result.chunk.content.lower()
            
            if "unittest" in content or "from unittest import" in content:
                framework = {
                    "name": "unittest",
                    "file_pattern": "test_*.py",
                    "imports": ["unittest"],
                    "class_based": True,
                }
                break
            elif "pytest" in content or "@pytest" in content:
                framework = {
                    "name": "pytest",
                    "file_pattern": "test_*.py",
                    "imports": ["pytest"],
                    "class_based": False,
                }
                break
            elif "jest" in result.chunk.file_path.lower():
                framework = {
                    "name": "jest",
                    "file_pattern": "*.test.js",
                    "imports": [],
                }
                break
        
        return framework
    
    def _detect_fixtures(self, context: RetrievalContext) -> Dict:
        """Detect available test fixtures."""
        fixtures = {}
        
        for result in context.results:
            content = result.chunk.content
            
            # Pytest fixtures
            fixture_matches = re.findall(
                r'@pytest\.fixture[^\n]*\ndef\s+(\w+)',
                content,
            )
            for name in fixture_matches:
                fixtures[name] = {
                    "file": result.chunk.file_path,
                    "type": "pytest",
                }
            
            # setUp/tearDown for unittest
            if "def setUp(" in content:
                fixtures["setUp"] = {
                    "file": result.chunk.file_path,
                    "type": "unittest",
                }
            if "def tearDown(" in content:
                fixtures["tearDown"] = {
                    "file": result.chunk.file_path,
                    "type": "unittest",
                }
        
        return fixtures
    
    def _generate_tests(
        self,
        request: str,
        test_context: RetrievalContext,
        code_context: Optional[RetrievalContext],
        framework: Dict,
        fixtures: Dict,
        target_code: Optional[str],
    ) -> Dict:
        """Generate tests using LLM."""
        # Build prompt
        fixture_info = ""
        if fixtures:
            fixture_info = "Available fixtures:\n" + "\n".join([
                f"- {name} (from {info['file']})"
                for name, info in fixtures.items()
            ])
        
        system_prompt = f"""You are a test generation agent using {framework['name']}.

Generate tests that:
1. Follow the exact style and patterns of existing tests in the repository
2. Use appropriate assertions
3. Cover edge cases and error handling
4. Use existing fixtures when applicable
5. Include clear test names and docstrings

{fixture_info}

IMPORTANT: Generate realistic, runnable tests. Do not generate placeholder or TODO tests."""

        prompt_parts = []
        
        if test_context.context_text:
            prompt_parts.append(f"### Existing Test Examples ###\n{test_context.context_text}")
        
        if code_context and code_context.context_text:
            prompt_parts.append(f"### Code to Test ###\n{code_context.context_text}")
        elif target_code:
            prompt_parts.append(f"### Code to Test ###\n```\n{target_code}\n```")
        
        prompt_parts.append(f"""### Request ###
{request}

### Instructions ###
Generate {framework['name']} tests following the patterns above. Include:
1. Import statements
2. Any necessary fixtures or setup
3. Test functions with descriptive names
4. Appropriate assertions
5. Brief docstrings explaining each test

Format your response as:
EXPLANATION:
[What the tests cover]

TESTS:
```python
[Generated test code]
```

ASSUMPTIONS:
[Any assumptions about the code being tested]""")

        prompt = "\n\n".join(prompt_parts)
        
        result = self.llm.generate(
            prompt,
            system_prompt=system_prompt,
            enable_reasoning=True,
            temperature=0.3,
        )
        
        # Parse response
        content = result["content"]
        
        # Extract test code
        code_match = re.search(r'```[\w]*\n(.*?)```', content, re.DOTALL)
        if code_match:
            tests = code_match.group(1).strip()
        else:
            tests = content
        
        # Extract explanation
        explanation = ""
        exp_match = re.search(r'EXPLANATION:\s*(.*?)(?:TESTS:|$)', content, re.DOTALL)
        if exp_match:
            explanation = exp_match.group(1).strip()
        
        # Check for warnings
        warnings = []
        if "mock" in tests.lower() and "mock" not in str(fixtures):
            warnings.append("Uses mocking which may require additional setup")
        if "async" in tests.lower():
            warnings.append("Contains async tests - ensure pytest-asyncio is installed")
        
        return {
            "success": True,
            "tests": tests,
            "explanation": explanation,
            "confidence": "medium" if test_context.results else "low",
            "reasoning": result.get("reasoning"),
            "assumptions": [],
            "warnings": warnings,
        }
    
    def generate_for_function(
        self,
        function_name: str,
        file_path: str,
    ) -> AgentResponse:
        """Generate tests for a specific function."""
        # Get function context
        context = self.get_context(
            f"function {function_name}",
            file_filter=[file_path],
        )
        
        if not context.results:
            return self.safe_refuse(
                f"Could not find function '{function_name}' in '{file_path}'"
            )
        
        request = f"Generate comprehensive tests for the function '{function_name}' from {file_path}"
        
        return self.process(request, target_file=file_path)
    
    def suggest_coverage(self, file_path: str) -> AgentResponse:
        """Suggest what tests are needed for a file."""
        # Get file content
        context = self.get_context(f"code in {file_path}", file_filter=[file_path])
        
        if not context.results:
            return self.safe_refuse(f"File '{file_path}' not found")
        
        prompt = f"""Analyze this code and suggest what tests should be written:

{context.context_text}

List:
1. Functions/methods that need tests
2. Edge cases to cover
3. Error conditions to test
4. Integration points to verify"""

        result = self.llm.generate(
            prompt,
            system_prompt="You are a test coverage analyst. Suggest comprehensive test coverage.",
            enable_reasoning=True,
        )
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=context.citations,
            confidence="medium",
            reasoning=result.get("reasoning"),
        )


def create_test_gen_agent(repo_name: str) -> TestGenAgent:
    """Create a test generation agent for a repository."""
    return TestGenAgent(repo_name)
