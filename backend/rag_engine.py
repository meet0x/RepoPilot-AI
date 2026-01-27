"""
RepoPilot AI - RAG Engine
Core RAG (Retrieval-Augmented Generation) engine for grounded responses.
"""

import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class Confidence(Enum):
    """Confidence levels for grounded responses."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


@dataclass
class Source:
    """A source citation from the repository."""
    file_path: str
    start_line: int
    end_line: int
    content_preview: str
    relevance: float  # 0.0 to 1.0
    chunk_type: str  # function, class, module, doc, config
    name: str
    
    def to_citation(self) -> str:
        """Format as citation string."""
        return f"{self.file_path}:L{self.start_line}-{self.end_line}"


@dataclass
class GroundedResponse:
    """A response grounded in repository content."""
    answer: str
    sources: List[Source]
    confidence: Confidence
    reasoning: Optional[str] = None
    sub_queries: List[str] = field(default_factory=list)
    missing_info: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    is_refusal: bool = False
    refusal_reason: Optional[str] = None


@dataclass 
class SubQuery:
    """A decomposed sub-query."""
    query: str
    topic: str
    answered: bool = False
    sources: List[Source] = field(default_factory=list)


class RAGEngine:
    """
    RAG Engine for grounded code understanding.
    
    Implements:
    - Query decomposition
    - Grounded retrieval
    - Confidence scoring
    - Hallucination detection
    - Safe refusal
    """
    
    # Keywords that suggest code generation request
    GENERATION_KEYWORDS = [
        "generate", "create", "write", "make", "build", 
        "implement", "add", "new", "scaffold"
    ]
    
    # Keywords for test generation
    TEST_KEYWORDS = [
        "test", "pytest", "unittest", "spec", "jest"
    ]
    
    def __init__(self):
        from backend.indexer import get_indexer
        from backend.repo_manager import get_repo_manager
        
        self.indexer = get_indexer()
        self.repo_manager = get_repo_manager()
    
    def process_query(
        self, 
        repo_name: str, 
        query: str,
        agent_type: str = "qa"
    ) -> GroundedResponse:
        """
        Process a query with full RAG pipeline.
        
        Args:
            repo_name: Repository to query
            query: User's question
            agent_type: Type of agent (qa, codegen, testgen, etc.)
            
        Returns:
            GroundedResponse with answer, sources, confidence
        """
        # Step 1: Decompose query
        sub_queries = self.decompose_query(query)
        
        # Step 2: Retrieve context for each sub-query
        all_sources = []
        for sq in sub_queries:
            sources = self.retrieve_context(repo_name, sq.query)
            sq.sources = sources
            sq.answered = len(sources) > 0
            all_sources.extend(sources)
        
        # Step 3: Deduplicate and rank sources
        sources = self._dedupe_sources(all_sources)
        
        # Step 4: Calculate confidence
        confidence = self._calculate_confidence(sources, sub_queries)
        
        # Step 5: Check for generation request
        is_generation = self._is_generation_request(query)
        
        # Step 6: Hallucination check - should we refuse?
        should_refuse, refusal_reason = self._should_refuse(
            query, sources, confidence, is_generation, agent_type
        )
        
        if should_refuse:
            return self._build_refusal(
                query, refusal_reason, sub_queries, sources
            )
        
        # Step 7: Build context for LLM
        context = self._build_context(sources, sub_queries)
        
        # Step 8: Get LLM response
        answer, reasoning = self._get_llm_response(
            query, context, agent_type, is_generation
        )
        
        # Step 9: Build explainability metadata
        missing = [sq.query for sq in sub_queries if not sq.answered]
        assumptions = self._detect_assumptions(sources, query)
        risks = self._assess_risks(sources, is_generation)
        
        return GroundedResponse(
            answer=answer,
            sources=sources,
            confidence=confidence,
            reasoning=reasoning,
            sub_queries=[sq.query for sq in sub_queries],
            missing_info=missing,
            assumptions=assumptions,
            risks=risks,
        )
    
    def decompose_query(self, query: str) -> List[SubQuery]:
        """
        Decompose a complex query into sub-queries.
        
        Handles:
        - Multi-topic queries ("X and Y")
        - Dependent queries ("how does X use Y")
        - Compound questions
        """
        sub_queries = []
        
        # Check for "and" conjunctions
        if " and " in query.lower():
            parts = re.split(r'\s+and\s+', query, flags=re.IGNORECASE)
            for i, part in enumerate(parts):
                part = part.strip()
                if part:
                    topic = f"topic_{i+1}"
                    sub_queries.append(SubQuery(query=part, topic=topic))
        
        # Check for multiple questions
        elif "?" in query and query.count("?") > 1:
            parts = query.split("?")
            for i, part in enumerate(parts):
                part = part.strip()
                if part and len(part) > 10:
                    sub_queries.append(SubQuery(query=part + "?", topic=f"q_{i+1}"))
        
        # Single query
        if not sub_queries:
            sub_queries.append(SubQuery(query=query, topic="main"))
        
        return sub_queries
    
    def retrieve_context(
        self, 
        repo_name: str, 
        query: str,
        top_k: int = 10
    ) -> List[Source]:
        """
        Retrieve relevant code chunks for a query.
        """
        chunks = self.indexer.search_chunks(repo_name, query, top_k=top_k)
        
        sources = []
        for i, chunk in enumerate(chunks):
            # Calculate relevance based on position and match quality
            relevance = 1.0 - (i * 0.1)  # Simple position-based scoring
            
            sources.append(Source(
                file_path=chunk.file_path,
                start_line=chunk.start_line,
                end_line=chunk.end_line,
                content_preview=chunk.content[:200],
                relevance=max(0.1, relevance),
                chunk_type=chunk.chunk_type,
                name=chunk.name,
            ))
        
        return sources
    
    def _dedupe_sources(self, sources: List[Source]) -> List[Source]:
        """Remove duplicate sources and keep highest relevance."""
        seen = {}
        for source in sources:
            key = f"{source.file_path}:{source.start_line}"
            if key not in seen or source.relevance > seen[key].relevance:
                seen[key] = source
        
        # Sort by relevance
        return sorted(seen.values(), key=lambda s: s.relevance, reverse=True)[:10]
    
    def _calculate_confidence(
        self, 
        sources: List[Source],
        sub_queries: List[SubQuery]
    ) -> Confidence:
        """Calculate confidence level based on sources and coverage."""
        if not sources:
            return Confidence.NONE
        
        # Check how many sub-queries were answered
        answered = sum(1 for sq in sub_queries if sq.answered)
        total = len(sub_queries)
        coverage = answered / total if total > 0 else 0
        
        # Check source quality
        high_relevance = sum(1 for s in sources if s.relevance > 0.7)
        
        if coverage >= 0.8 and high_relevance >= 3:
            return Confidence.HIGH
        elif coverage >= 0.5 and high_relevance >= 1:
            return Confidence.MEDIUM
        else:
            return Confidence.LOW
    
    def _is_generation_request(self, query: str) -> bool:
        """Check if query is requesting code generation."""
        query_lower = query.lower()
        return any(kw in query_lower for kw in self.GENERATION_KEYWORDS)
    
    def _should_refuse(
        self,
        query: str,
        sources: List[Source],
        confidence: Confidence,
        is_generation: bool,
        agent_type: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Determine if we should refuse to answer.
        
        Returns:
            (should_refuse, reason)
        """
        # No sources at all
        if not sources:
            return True, "No relevant code found in the repository for this query."
        
        # Generation request with low confidence
        if is_generation and confidence in [Confidence.LOW, Confidence.NONE]:
            return True, "Not enough context to generate code safely. No patterns found to follow."
        
        # Code generation without patterns
        if is_generation and agent_type in ["codegen", "testgen"]:
            has_patterns = any(
                s.chunk_type in ["function", "class"] 
                for s in sources
            )
            if not has_patterns:
                return True, "Cannot find existing code patterns to follow for generation."
        
        return False, None
    
    def _build_refusal(
        self,
        query: str,
        reason: str,
        sub_queries: List[SubQuery],
        sources: List[Source]
    ) -> GroundedResponse:
        """Build a safe refusal response."""
        # Generate helpful suggestions
        suggestions = self._generate_suggestions(query, sources)
        
        answer = f"""I cannot confidently answer this question.

**Reason:** {reason}

**What I found:**
{self._summarize_sources(sources) if sources else "No relevant code was found."}

**Suggestions:**
{chr(10).join(f"- {s}" for s in suggestions)}
"""
        
        return GroundedResponse(
            answer=answer,
            sources=sources,
            confidence=Confidence.NONE,
            sub_queries=[sq.query for sq in sub_queries],
            missing_info=[sq.query for sq in sub_queries if not sq.answered],
            is_refusal=True,
            refusal_reason=reason,
        )
    
    def _summarize_sources(self, sources: List[Source]) -> str:
        """Create a brief summary of found sources."""
        if not sources:
            return "None"
        
        lines = []
        for s in sources[:3]:
            lines.append(f"- `{s.file_path}`: {s.chunk_type} `{s.name}`")
        
        if len(sources) > 3:
            lines.append(f"- ...and {len(sources) - 3} more")
        
        return "\n".join(lines)
    
    def _generate_suggestions(self, query: str, sources: List[Source]) -> List[str]:
        """Generate helpful alternative queries."""
        suggestions = []
        
        if not sources:
            suggestions.extend([
                "Try searching for specific file names",
                "Ask about the project structure first",
                "Check what files exist in specific directories",
            ])
        else:
            # Suggest queries based on what was found
            file_types = set(s.chunk_type for s in sources)
            
            if "function" in file_types:
                suggestions.append("Ask about specific functions that were found")
            if "class" in file_types:
                suggestions.append("Ask about the classes and their relationships")
            
            suggestions.append(f"Explore files like: {sources[0].file_path}")
        
        return suggestions[:3]
    
    def _build_context(
        self, 
        sources: List[Source],
        sub_queries: List[SubQuery]
    ) -> str:
        """Build context string for LLM."""
        context_parts = []
        
        # Add sub-query breakdown
        if len(sub_queries) > 1:
            context_parts.append("## Query Breakdown")
            for sq in sub_queries:
                status = "✓" if sq.answered else "✗"
                context_parts.append(f"- [{status}] {sq.query}")
            context_parts.append("")
        
        # Add source code
        context_parts.append("## Repository Context")
        
        for source in sources[:7]:  # Limit to top 7 sources
            context_parts.append(f"""
### {source.file_path} (L{source.start_line}-{source.end_line})
Type: {source.chunk_type} | Name: {source.name}
```
{source.content_preview}
```
""")
        
        return "\n".join(context_parts)
    
    def _get_llm_response(
        self,
        query: str,
        context: str,
        agent_type: str,
        is_generation: bool
    ) -> Tuple[str, Optional[str]]:
        """Get response from LLM with grounding."""
        from ml_models.llm_client import get_llm_client
        
        client = get_llm_client()
        
        # Build system prompt based on agent type
        system_prompts = {
            "qa": """You answer questions about code repositories.
RULES:
- ONLY use information from the provided context
- ALWAYS cite file paths and line numbers
- Say "I cannot find this" if information is missing
- Never invent code that isn't shown""",

            "codegen": """You generate code following repository patterns.
RULES:
- ONLY generate when patterns exist in context
- Match the style and conventions shown
- Include clear comments explaining the code
- Warn about any assumptions made""",

            "testgen": """You generate tests following repository patterns.
RULES:
- Follow the testing framework in the context
- Match existing test structure and naming
- Cover edge cases visible in the code
- Reference the actual functions being tested""",

            "explainer": """You explain code from repositories.
RULES:
- Explain what the code actually does
- Reference specific lines and functions
- Use examples from the context
- Admit when something is unclear""",

            "reviewer": """You review code for issues.
RULES:
- Compare against patterns in the repository
- Identify real issues, not style preferences
- Reference better examples from the codebase
- Be constructive and specific""",

            "docs": """You generate documentation.
RULES:
- Follow existing doc format in the repo
- Document only what exists in context
- Include actual parameter types and returns
- Add examples from the codebase""",
        }
        
        system = system_prompts.get(agent_type, system_prompts["qa"])
        
        full_prompt = f"""
{context}

---

## User Query
{query}

---

Provide a grounded response based ONLY on the repository context above.
{"Include code generation following the patterns shown." if is_generation else ""}
Always cite specific files (file.py:L10-20) for your claims.
"""
        
        result = client.chat(
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": full_prompt}
            ],
            enable_reasoning=True,
            temperature=0.3 if is_generation else 0.5,
        )
        
        return (
            result.get("content", "No response generated."),
            str(result.get("reasoning")) if result.get("reasoning") else None
        )
    
    def _detect_assumptions(self, sources: List[Source], query: str) -> List[str]:
        """Detect assumptions being made."""
        assumptions = []
        
        if not sources:
            assumptions.append("No code context available - response based on general knowledge")
        
        # Check for incomplete context
        if len(sources) < 3:
            assumptions.append("Limited code samples - may not represent full codebase")
        
        # Check if we have mixed types
        types = set(s.chunk_type for s in sources)
        if "config" not in types:
            assumptions.append("No configuration files in context")
        if "module" not in types and len(sources) > 0:
            assumptions.append("Viewing partial files only")
        
        return assumptions
    
    def _assess_risks(self, sources: List[Source], is_generation: bool) -> List[str]:
        """Assess risks of the response."""
        risks = []
        
        if is_generation:
            risks.append("Generated code should be reviewed before use")
            risks.append("May not account for all edge cases")
        
        if not sources:
            risks.append("Response not grounded in repository code")
        
        # Check for test coverage
        has_tests = any("test" in s.file_path.lower() for s in sources)
        if not has_tests:
            risks.append("No test files in context - testing impact unknown")
        
        return risks


# Singleton
_rag_engine: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    """Get or create the RAG engine instance."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
