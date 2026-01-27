"""
RepoPilot AI - Explainer Agent

Generates explanations for all outputs.
Documents assumptions, limitations, and pattern conflicts.
"""

from typing import Optional, List, Dict, Any
import re

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from agents.base_agent import BaseAgent, AgentResponse


class ExplainerAgent(BaseAgent):
    """
    Agent for generating explanations and documentation.
    
    Features:
    - Explains generated code
    - Documents assumptions and limitations
    - Detects and explains pattern conflicts
    - Provides risk assessments
    """
    
    name = "Explainer Agent"
    description = "Generates clear explanations and documentation for code and decisions"
    
    def __init__(self, repo_name: str):
        """Initialize Explainer Agent."""
        super().__init__(repo_name)
    
    def process(
        self,
        request: str,
        content_to_explain: Optional[str] = None,
        **kwargs,
    ) -> AgentResponse:
        """
        Generate an explanation.
        
        Args:
            request: What to explain or document
            content_to_explain: Optional specific content
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse with explanation
        """
        if content_to_explain:
            return self.explain_code(content_to_explain, request)
        else:
            return self.explain_concept(request)
    
    def explain_code(self, code: str, context: str = "") -> AgentResponse:
        """Explain a piece of code."""
        prompt = f"""Explain the following code in detail:

```
{code}
```

{f"Additional context: {context}" if context else ""}

Provide:
1. What the code does (high-level purpose)
2. How it works (step-by-step breakdown)
3. Key concepts or patterns used
4. Any potential issues or improvements"""

        result = self.llm.generate(
            prompt,
            system_prompt="You are a code documentation expert. Provide clear, technical explanations.",
            enable_reasoning=True,
        )
        
        return AgentResponse(
            success=True,
            content=result["content"],
            confidence="high",
            reasoning=result.get("reasoning"),
        )
    
    def explain_concept(self, concept: str) -> AgentResponse:
        """Explain a concept in the context of the repository."""
        # Get relevant context
        context = self.get_context(concept)
        
        prompt = f"""Explain the following concept in the context of this repository:

Concept: {concept}

Repository Context:
{context.context_text if context.results else "No specific examples found."}

Provide:
1. General explanation of the concept
2. How it's used in this repository (if examples found)
3. Related patterns or files
4. Best practices"""

        result = self.llm.generate(
            prompt,
            system_prompt=self.get_system_prompt(),
            enable_reasoning=True,
        )
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=context.citations if context.results else [],
            confidence="medium" if context.results else "low",
            reasoning=result.get("reasoning"),
        )
    
    def explain_agent_response(self, response: AgentResponse) -> str:
        """Generate a human-readable explanation of an agent response."""
        explanation_parts = []
        
        # Main content summary
        explanation_parts.append("## Response Summary")
        explanation_parts.append(response.content[:500] + "..." if len(response.content) > 500 else response.content)
        
        # Confidence
        confidence_emoji = {
            "high": "✅",
            "medium": "⚠️",
            "low": "⚡",
            "insufficient": "❌",
        }
        explanation_parts.append(f"\n## Confidence: {confidence_emoji.get(response.confidence, '❓')} {response.confidence.upper()}")
        
        # Citations
        if response.citations:
            explanation_parts.append("\n## Sources")
            for citation in response.citations[:5]:
                explanation_parts.append(f"- {citation}")
        
        # Assumptions
        if response.assumptions:
            explanation_parts.append("\n## Assumptions Made")
            for assumption in response.assumptions:
                explanation_parts.append(f"- {assumption}")
        
        # Limitations
        if response.limitations:
            explanation_parts.append("\n## Limitations")
            for limitation in response.limitations:
                explanation_parts.append(f"- {limitation}")
        
        # Warnings
        if response.warnings:
            explanation_parts.append("\n## ⚠️ Warnings")
            for warning in response.warnings:
                explanation_parts.append(f"- {warning}")
        
        return "\n".join(explanation_parts)
    
    def detect_pattern_conflicts(self, file_paths: List[str] = None) -> AgentResponse:
        """Detect conflicting patterns in the codebase."""
        # Get code samples
        if file_paths:
            all_results = []
            for path in file_paths:
                context = self.get_context(f"code in {path}", file_filter=[path])
                all_results.extend(context.results)
        else:
            context = self.get_context("code pattern style convention")
            all_results = context.results
        
        if not all_results:
            return AgentResponse(
                success=True,
                content="No code patterns found to analyze.",
                confidence="low",
            )
        
        # Build analysis prompt
        samples = "\n\n".join([
            f"### {r.chunk.file_path}\n```{r.chunk.language}\n{r.chunk.content[:500]}\n```"
            for r in all_results[:6]
        ])
        
        prompt = f"""Analyze these code samples for pattern consistency:

{samples}

Identify:
1. Consistent patterns (naming, structure, style)
2. Conflicting patterns (inconsistencies between files)
3. Recommendations for harmonizing patterns

Be specific about which files exhibit which patterns."""

        result = self.llm.generate(
            prompt,
            system_prompt="You are a code consistency analyst. Identify pattern conflicts objectively.",
            enable_reasoning=True,
        )
        
        citations = [r.citation for r in all_results[:6]]
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=citations,
            confidence="medium",
            reasoning=result.get("reasoning"),
            assumptions=["Analysis based on sampled code from repository"],
            limitations=["May not cover all files in the repository"],
        )
    
    def generate_documentation(
        self,
        target: str,
        doc_type: str = "readme",
    ) -> AgentResponse:
        """Generate documentation for code or the repository."""
        # Get relevant context
        context = self.get_context(target)
        
        doc_prompts = {
            "readme": "Generate a README section explaining this code/feature.",
            "docstring": "Generate docstrings for functions and classes.",
            "api": "Generate API documentation for this code.",
            "tutorial": "Generate a tutorial explaining how to use this code.",
        }
        
        doc_instruction = doc_prompts.get(doc_type, doc_prompts["readme"])
        
        prompt = f"""{doc_instruction}

Target: {target}

Code Context:
{context.context_text if context.results else "No specific code found. Generate general documentation."}

Include:
- Clear explanations
- Usage examples where applicable
- Parameter/return descriptions
- Any warnings or notes"""

        result = self.llm.generate(
            prompt,
            system_prompt="You are a technical writer. Generate clear, comprehensive documentation.",
            enable_reasoning=True,
        )
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=context.citations if context.results else [],
            confidence="medium",
            reasoning=result.get("reasoning"),
            metadata={"doc_type": doc_type},
        )


def create_explainer_agent(repo_name: str) -> ExplainerAgent:
    """Create an explainer agent for a repository."""
    return ExplainerAgent(repo_name)
