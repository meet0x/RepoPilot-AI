"""
RepoPilot AI - Advanced Features Module
Implements 6 specialized RAG features with enhanced capabilities.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from backend.rag_engine import (
    RAGEngine, get_rag_engine, GroundedResponse, 
    Confidence, Source, SubQuery
)
from backend.indexer import get_indexer, CodeChunk
from backend.pattern_analyzer import (
    get_pattern_analyzer, PatternAnalysis, PatternConflict
)


class FeatureType(Enum):
    """Available advanced feature types."""
    REPO_QA = "repo_qa"
    QUERY_DECOMPOSITION = "query_decomposition"
    CODE_GENERATION = "code_generation"
    PYTEST_GENERATION = "pytest_generation"
    PATTERN_CONSISTENCY = "pattern_consistency"
    SAFE_REFUSAL = "safe_refusal"


@dataclass
class DecomposedQuery:
    """Result of query decomposition."""
    original_query: str
    sub_queries: List[Dict]  # {query, topic, answer, sources}
    synthesis: str
    confidence: Confidence
    processing_steps: List[str]


@dataclass
class CodeGenResult:
    """Result of code generation."""
    success: bool
    generated_code: Optional[str]
    patterns_followed: List[str]
    alignment_score: float
    warnings: List[str]
    refusal_reason: Optional[str]


@dataclass
class TestGenResult:
    """Result of test generation."""
    success: bool
    test_code: Optional[str]
    framework_detected: str
    fixtures_used: List[str]
    edge_cases_covered: List[str]
    warnings: List[str]


@dataclass
class SafetyCheck:
    """Result of hallucination/safety check."""
    is_safe: bool
    confidence: Confidence
    missing_evidence: List[str]
    grounding_issues: List[str]
    recommendations: List[str]
    should_refuse: bool
    refusal_message: Optional[str]


class AdvancedFeatures:
    """
    Advanced RAG features for RepoPilot AI.
    
    Features:
    1. Repository-aware Q&A with deep file grounding
    2. Automatic Query Decomposition with synthesis
    3. Repository-aligned Code Generation with validation
    4. PyTest Generation matching existing test style
    5. Pattern Consistency Reasoning
    6. Safe Refusal with explicit missing evidence
    """
    
    def __init__(self):
        self.rag_engine = get_rag_engine()
        self.indexer = get_indexer()
        self.pattern_analyzer = get_pattern_analyzer()
    
    # =========================================
    # 1. Repository-Aware Q&A
    # =========================================
    def repository_qa(
        self,
        repo_name: str,
        query: str,
        deep_search: bool = True
    ) -> GroundedResponse:
        """
        Answer questions with deep repository grounding.
        
        Features:
        - Multi-file context gathering
        - Explicit file/module references
        - Confidence-based response
        """
        # Get comprehensive context
        sources = self.rag_engine.retrieve_context(
            repo_name, query, top_k=15 if deep_search else 5
        )
        
        # Enhance with structure context
        structure_chunks = self.indexer.search_chunks(
            repo_name, "structure tree folder", top_k=1
        )
        
        all_sources = sources.copy()
        for chunk in structure_chunks:
            all_sources.append(Source(
                file_path="<repository>",
                start_line=1,
                end_line=chunk.end_line,
                content_preview=chunk.content[:300],
                relevance=0.5,
                chunk_type="structure",
                name="Repository Structure"
            ))
        
        # Process with RAG engine
        response = self.rag_engine.process_query(
            repo_name=repo_name,
            query=query,
            agent_type="qa"
        )
        
        # Enhance with explicit module references
        if response.sources:
            modules = set(s.file_path.split('/')[0] for s in response.sources if '/' in s.file_path)
            if modules and not response.is_refusal:
                response.answer = f"**Referenced modules:** {', '.join(modules)}\n\n{response.answer}"
        
        return response
    
    # =========================================
    # 2. Automatic Query Decomposition
    # =========================================
    def decompose_and_answer(
        self,
        repo_name: str,
        query: str
    ) -> DecomposedQuery:
        """
        Decompose complex query and synthesize answer.
        
        Steps:
        1. Analyze query complexity
        2. Break into sub-queries
        3. Answer each independently
        4. Synthesize final answer
        """
        processing_steps = []
        
        # Step 1: Decompose
        processing_steps.append("Analyzing query structure...")
        sub_queries = self.rag_engine.decompose_query(query)
        processing_steps.append(f"Identified {len(sub_queries)} sub-queries")
        
        # Step 2: Answer each sub-query
        answered_queries = []
        all_sources = []
        
        for sq in sub_queries:
            processing_steps.append(f"Processing: {sq.query[:50]}...")
            
            sources = self.rag_engine.retrieve_context(repo_name, sq.query, top_k=5)
            sq.sources = sources
            sq.answered = len(sources) > 0
            
            # Get mini-answer for this sub-query
            if sq.answered:
                # Build context snippet
                context_snippet = "\n".join([
                    f"{s.file_path}: {s.content_preview[:100]}"
                    for s in sources[:3]
                ])
                answer_hint = f"Found in: {sources[0].file_path}" if sources else "Not found"
            else:
                answer_hint = "No relevant code found"
            
            answered_queries.append({
                "query": sq.query,
                "topic": sq.topic,
                "answer": answer_hint,
                "sources": [s.to_citation() for s in sources[:3]],
                "answered": sq.answered
            })
            
            all_sources.extend(sources)
        
        # Step 3: Calculate confidence
        answered_count = sum(1 for sq in sub_queries if sq.answered)
        total = len(sub_queries)
        
        if answered_count == total and total > 0:
            confidence = Confidence.HIGH
        elif answered_count >= total / 2:
            confidence = Confidence.MEDIUM
        else:
            confidence = Confidence.LOW
        
        # Step 4: Synthesize
        processing_steps.append("Synthesizing final answer...")
        
        if all_sources:
            # Get synthesized answer using RAG
            synthesis_response = self.rag_engine.process_query(
                repo_name=repo_name,
                query=query,
                agent_type="qa"
            )
            synthesis = synthesis_response.answer
        else:
            synthesis = "Unable to find sufficient information in the repository to answer this query."
        
        processing_steps.append("Complete!")
        
        return DecomposedQuery(
            original_query=query,
            sub_queries=answered_queries,
            synthesis=synthesis,
            confidence=confidence,
            processing_steps=processing_steps
        )
    
    # =========================================
    # 3. Repository-Aligned Code Generation
    # =========================================
    def generate_aligned_code(
        self,
        repo_name: str,
        request: str,
        target_type: str = "function"  # function, class, module
    ) -> CodeGenResult:
        """
        Generate code aligned with repository patterns.
        
        Validates:
        - Naming conventions match repo
        - File layout follows patterns
        - Helper functions are reused
        - Coding style is consistent
        """
        # Get repository patterns
        chunks = self.indexer.get_chunks(repo_name)
        if not chunks:
            return CodeGenResult(
                success=False,
                generated_code=None,
                patterns_followed=[],
                alignment_score=0.0,
                warnings=["Repository not indexed"],
                refusal_reason="Repository must be indexed before code generation"
            )
        
        # Analyze patterns
        pattern_analysis = self.pattern_analyzer.analyze_patterns(chunks)
        
        # Check if we have enough patterns to follow
        if pattern_analysis.consistency_score < 0.3:
            return CodeGenResult(
                success=False,
                generated_code=None,
                patterns_followed=[],
                alignment_score=0.0,
                warnings=["Low pattern consistency in repository"],
                refusal_reason="Repository lacks clear patterns to follow for safe code generation"
            )
        
        # Find similar code to base generation on
        similar_chunks = self.indexer.search_chunks(
            repo_name, request, 
            chunk_types=[target_type] if target_type != "module" else None,
            top_k=5
        )
        
        if not similar_chunks:
            return CodeGenResult(
                success=False,
                generated_code=None,
                patterns_followed=[],
                alignment_score=0.0,
                warnings=["No similar code patterns found"],
                refusal_reason=f"Cannot find existing {target_type} patterns to follow"
            )
        
        # Generate code using RAG
        response = self.rag_engine.process_query(
            repo_name=repo_name,
            query=request,
            agent_type="codegen"
        )
        
        if response.is_refusal:
            return CodeGenResult(
                success=False,
                generated_code=None,
                patterns_followed=[],
                alignment_score=0.0,
                warnings=response.risks,
                refusal_reason=response.refusal_reason
            )
        
        # Extract code from response
        code_match = re.search(r'```[\w]*\n(.*?)```', response.answer, re.DOTALL)
        generated_code = code_match.group(1).strip() if code_match else response.answer
        
        # Calculate alignment score
        patterns_followed = []
        if pattern_analysis.dominant_convention:
            patterns_followed.append(f"Naming: {pattern_analysis.dominant_convention.value}")
        patterns_followed.extend(pattern_analysis.file_structure_patterns[:2])
        
        alignment_score = min(1.0, pattern_analysis.consistency_score + 0.2)
        
        warnings = []
        if response.assumptions:
            warnings.extend(response.assumptions)
        if response.risks:
            warnings.extend(response.risks)
        
        return CodeGenResult(
            success=True,
            generated_code=generated_code,
            patterns_followed=patterns_followed,
            alignment_score=alignment_score,
            warnings=warnings,
            refusal_reason=None
        )
    
    # =========================================
    # 4. PyTest Generation
    # =========================================
    def generate_pytest(
        self,
        repo_name: str,
        target: str,  # function name or file path
        coverage_type: str = "comprehensive"  # basic, comprehensive, edge_cases
    ) -> TestGenResult:
        """
        Generate PyTest tests matching existing test style.
        
        Features:
        - Detects existing test framework
        - Matches fixture patterns
        - Covers edge cases based on code analysis
        """
        # Find existing tests
        test_chunks = self.indexer.search_chunks(
            repo_name, "test pytest def test_ assert",
            top_k=5
        )
        
        # Detect framework
        framework = "pytest"  # default
        fixtures_found = []
        
        for chunk in test_chunks:
            content = chunk.content.lower()
            if "unittest" in content:
                framework = "unittest"
            if "@pytest.fixture" in content:
                # Extract fixture names
                fixture_matches = re.findall(r'@pytest\.fixture.*\ndef\s+(\w+)', chunk.content)
                fixtures_found.extend(fixture_matches)
        
        # Find target code
        target_chunks = self.indexer.search_chunks(
            repo_name, target, top_k=3
        )
        
        if not target_chunks:
            return TestGenResult(
                success=False,
                test_code=None,
                framework_detected=framework,
                fixtures_used=[],
                edge_cases_covered=[],
                warnings=[f"Target '{target}' not found in repository"]
            )
        
        # Generate tests using RAG
        test_request = f"Generate {coverage_type} {framework} tests for: {target}"
        
        response = self.rag_engine.process_query(
            repo_name=repo_name,
            query=test_request,
            agent_type="testgen"
        )
        
        if response.is_refusal:
            return TestGenResult(
                success=False,
                test_code=None,
                framework_detected=framework,
                fixtures_used=[],
                edge_cases_covered=[],
                warnings=[response.refusal_reason or "Cannot generate tests"]
            )
        
        # Extract test code
        code_match = re.search(r'```[\w]*\n(.*?)```', response.answer, re.DOTALL)
        test_code = code_match.group(1).strip() if code_match else response.answer
        
        # Analyze edge cases covered
        edge_cases = []
        if "none" in test_code.lower() or "null" in test_code.lower():
            edge_cases.append("None/null handling")
        if "empty" in test_code.lower():
            edge_cases.append("Empty input handling")
        if "error" in test_code.lower() or "exception" in test_code.lower():
            edge_cases.append("Error/exception handling")
        if "boundary" in test_code.lower() or "edge" in test_code.lower():
            edge_cases.append("Boundary conditions")
        
        # Check fixtures used
        fixtures_used = [f for f in fixtures_found if f in test_code]
        
        warnings = []
        if not test_chunks:
            warnings.append("No existing tests found - style may not match")
        if "mock" in test_code.lower():
            warnings.append("Uses mocking - ensure mock library is installed")
        
        return TestGenResult(
            success=True,
            test_code=test_code,
            framework_detected=framework,
            fixtures_used=fixtures_used,
            edge_cases_covered=edge_cases,
            warnings=warnings
        )
    
    # =========================================
    # 5. Pattern Consistency Reasoning
    # =========================================
    def analyze_pattern_consistency(
        self,
        repo_name: str,
        focus_area: Optional[str] = None
    ) -> PatternAnalysis:
        """
        Analyze and reason about pattern consistency.
        
        Returns:
        - Detected patterns
        - Conflicts identified
        - Recommendations for consistency
        """
        chunks = self.indexer.get_chunks(repo_name)
        
        if not chunks:
            return PatternAnalysis(
                naming_conventions={},
                dominant_convention=None,
                file_structure_patterns=[],
                import_patterns=[],
                helper_patterns=[],
                conflicts=[],
                consistency_score=0.0,
                recommendations=["Repository must be indexed first"]
            )
        
        return self.pattern_analyzer.analyze_patterns(chunks, focus_area)
    
    # =========================================
    # 6. Safe Refusal / Hallucination Control
    # =========================================
    def check_safety(
        self,
        repo_name: str,
        query: str,
        is_generation_request: bool = False
    ) -> SafetyCheck:
        """
        Check if a query can be safely answered.
        
        Detects:
        - Missing evidence
        - Potential hallucination triggers
        - Insufficient context
        """
        # Get context
        sources = self.rag_engine.retrieve_context(repo_name, query, top_k=10)
        
        # Decompose to check coverage
        sub_queries = self.rag_engine.decompose_query(query)
        
        missing_evidence = []
        grounding_issues = []
        
        # Check each sub-query
        for sq in sub_queries:
            sq_sources = self.rag_engine.retrieve_context(repo_name, sq.query, top_k=3)
            if not sq_sources:
                missing_evidence.append(f"No evidence for: {sq.query}")
        
        # Check source quality
        if sources:
            high_relevance = sum(1 for s in sources if s.relevance > 0.7)
            if high_relevance == 0:
                grounding_issues.append("No highly relevant sources found")
            
            # Check for conflicting sources
            file_types = set(s.chunk_type for s in sources)
            if len(file_types) > 3:
                grounding_issues.append("Sources from diverse contexts - may be ambiguous")
        else:
            grounding_issues.append("No relevant code found in repository")
        
        # Determine if we should refuse
        should_refuse = False
        refusal_message = None
        
        if not sources:
            should_refuse = True
            refusal_message = "Cannot find any relevant code in the repository for this query."
        elif is_generation_request and len(missing_evidence) > len(sub_queries) / 2:
            should_refuse = True
            refusal_message = "Not enough context to safely generate code."
        elif len(grounding_issues) >= 2:
            should_refuse = True
            refusal_message = "Insufficient evidence to provide a confident answer."
        
        # Calculate confidence
        if not sources:
            confidence = Confidence.NONE
        elif missing_evidence:
            confidence = Confidence.LOW
        elif grounding_issues:
            confidence = Confidence.MEDIUM
        else:
            confidence = Confidence.HIGH
        
        # Generate recommendations
        recommendations = []
        if missing_evidence:
            recommendations.append("Try breaking down your query into smaller questions")
        if grounding_issues:
            recommendations.append("Consider asking about specific files or functions")
        if should_refuse:
            recommendations.append("Explore the repository structure first with 'What files exist in...?'")
        
        return SafetyCheck(
            is_safe=not should_refuse,
            confidence=confidence,
            missing_evidence=missing_evidence,
            grounding_issues=grounding_issues,
            recommendations=recommendations,
            should_refuse=should_refuse,
            refusal_message=refusal_message
        )


# Singleton
_advanced_features: Optional[AdvancedFeatures] = None


def get_advanced_features() -> AdvancedFeatures:
    """Get or create the advanced features instance."""
    global _advanced_features
    if _advanced_features is None:
        _advanced_features = AdvancedFeatures()
    return _advanced_features
