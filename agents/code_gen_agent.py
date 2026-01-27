"""
RepoPilot AI - Code Generation Agent

Generates code aligned with repository patterns and conventions.
Only generates when explicitly requested and with proper grounding.
"""

from typing import Optional, List, Dict
import re

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from agents.base_agent import BaseAgent, AgentResponse
from backend.rag.retriever import RetrievalContext


class CodeGenAgent(BaseAgent):
    """
    Agent for generating code based on repository patterns.
    
    Features:
    - Pattern detection from existing code
    - Style matching
    - Risk assessment
    - Only generates when explicitly requested
    """
    
    name = "Code Generation Agent"
    description = "Generates code that follows existing repository patterns and conventions"
    
    def __init__(self, repo_name: str):
        """Initialize Code Generation Agent."""
        super().__init__(repo_name)
    
    def process(
        self,
        request: str,
        file_path: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs,
    ) -> AgentResponse:
        """
        Generate code based on request.
        
        Args:
            request: Description of code to generate
            file_path: Optional target file path for context
            language: Optional programming language
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse with generated code
        """
        self.add_to_history("user", request)
        
        # Get relevant patterns from repository
        pattern_context = self._get_pattern_context(request, language)
        
        if not pattern_context.results:
            return self.safe_refuse(
                "Could not find similar code patterns in the repository. "
                "Cannot generate code without examples to follow."
            )
        
        # Analyze patterns
        patterns = self._analyze_patterns(pattern_context)
        
        # Generate code
        generated = self._generate_code(request, pattern_context, patterns, language)
        
        if not generated["success"]:
            return self.safe_refuse(generated["reason"])
        
        # Assess risks
        risks = self._assess_risks(generated["code"], pattern_context)
        
        # Build response
        response = AgentResponse(
            success=True,
            content=generated["code"],
            citations=pattern_context.citations,
            confidence=generated["confidence"],
            reasoning=generated.get("reasoning"),
            assumptions=patterns["assumptions"],
            limitations=patterns["limitations"],
            warnings=risks,
            metadata={
                "language": generated.get("language", language),
                "patterns_used": patterns["patterns"],
                "explanation": generated.get("explanation", ""),
            },
        )
        
        self.add_to_history("assistant", generated["code"])
        
        return response
    
    def _get_pattern_context(
        self,
        request: str,
        language: Optional[str] = None,
    ) -> RetrievalContext:
        """Retrieve relevant code patterns."""
        # Enhance query for pattern matching
        pattern_query = f"code pattern example {request}"
        
        kwargs = {}
        if language:
            kwargs["language_filter"] = [language]
        
        return self.get_context(pattern_query, top_k=6, **kwargs)
    
    def _analyze_patterns(self, context: RetrievalContext) -> Dict:
        """Analyze patterns from retrieved code."""
        patterns = {
            "patterns": [],
            "assumptions": [],
            "limitations": [],
            "style": {},
        }
        
        if not context.results:
            return patterns
        
        # Analyze each chunk for patterns
        for result in context.results:
            chunk = result.chunk
            
            # Detect naming conventions
            if chunk.metadata and chunk.metadata.get("element_name"):
                name = chunk.metadata["element_name"]
                if "_" in name:
                    patterns["style"]["naming"] = "snake_case"
                elif name[0].isupper():
                    patterns["style"]["naming"] = "PascalCase"
                else:
                    patterns["style"]["naming"] = "camelCase"
            
            # Detect indentation
            lines = chunk.content.split("\n")
            for line in lines:
                stripped = line.lstrip()
                if stripped and line != stripped:
                    indent = line[:len(line) - len(stripped)]
                    if "\t" in indent:
                        patterns["style"]["indent"] = "tabs"
                    else:
                        patterns["style"]["indent"] = f"{len(indent)} spaces"
                    break
            
            patterns["patterns"].append({
                "file": chunk.file_path,
                "type": chunk.chunk_type,
                "language": chunk.language,
            })
        
        # Add assumptions
        if patterns["style"].get("naming"):
            patterns["assumptions"].append(
                f"Using {patterns['style']['naming']} naming convention based on existing code"
            )
        
        patterns["limitations"].append(
            f"Based on {len(context.results)} code examples from the repository"
        )
        
        return patterns
    
    def _generate_code(
        self,
        request: str,
        context: RetrievalContext,
        patterns: Dict,
        language: Optional[str],
    ) -> Dict:
        """Generate code using LLM with pattern context."""
        style_info = ""
        if patterns["style"]:
            style_info = "\n".join([
                f"- {k}: {v}" for k, v in patterns["style"].items()
            ])
        
        system_prompt = f"""You are a code generation agent. Generate code that:
1. Follows the patterns and style of the existing codebase
2. Uses consistent naming conventions
3. Includes appropriate comments and documentation
4. Is production-ready and error-handled

Style conventions detected in codebase:
{style_info if style_info else "- Follow general best practices"}

IMPORTANT: Only generate code that fits the patterns shown. Do not invent new patterns."""

        prompt = f"""### Existing Code Examples ###
{context.context_text}

### Request ###
{request}

### Instructions ###
Generate code that:
1. Follows the exact style and patterns shown in the examples above
2. Includes a brief explanation of what the code does
3. Notes any assumptions made

Format your response as:
EXPLANATION:
[Brief explanation]

CODE:
```
[Generated code]
```

ASSUMPTIONS:
[List any assumptions]"""

        result = self.llm.generate(
            prompt,
            system_prompt=system_prompt,
            enable_reasoning=True,
            temperature=0.4,  # Lower temperature for more consistent code
        )
        
        # Parse response
        content = result["content"]
        
        # Extract code block
        code_match = re.search(r'```[\w]*\n(.*?)```', content, re.DOTALL)
        if code_match:
            code = code_match.group(1).strip()
        else:
            # Try to find code without backticks
            code = content
        
        # Extract explanation
        explanation = ""
        exp_match = re.search(r'EXPLANATION:\s*(.*?)(?:CODE:|$)', content, re.DOTALL)
        if exp_match:
            explanation = exp_match.group(1).strip()
        
        # Determine language
        detected_lang = language
        if not detected_lang and context.results:
            detected_lang = context.results[0].chunk.language
        
        return {
            "success": True,
            "code": code,
            "explanation": explanation,
            "language": detected_lang,
            "confidence": "medium",
            "reasoning": result.get("reasoning"),
        }
    
    def _assess_risks(self, code: str, context: RetrievalContext) -> List[str]:
        """Assess risks in generated code."""
        risks = []
        
        # Check for potentially dangerous patterns
        dangerous_patterns = [
            ("eval(", "Contains eval() which can be a security risk"),
            ("exec(", "Contains exec() which can be a security risk"),
            ("os.system(", "Contains shell execution"),
            ("subprocess.call(", "Contains subprocess call"),
            ("__import__", "Contains dynamic import"),
            ("TODO", "Contains TODO comments"),
            ("FIXME", "Contains FIXME comments"),
        ]
        
        for pattern, warning in dangerous_patterns:
            if pattern in code:
                risks.append(warning)
        
        # Check if code significantly differs from patterns
        if len(code) > 500 and len(context.results) > 0:
            avg_chunk_size = sum(len(r.chunk.content) for r in context.results) / len(context.results)
            if len(code) > avg_chunk_size * 2:
                risks.append("Generated code is significantly larger than typical functions in this repository")
        
        return risks
    
    def generate_function(
        self,
        description: str,
        name: str,
        parameters: List[str] = None,
        return_type: str = None,
        language: str = None,
    ) -> AgentResponse:
        """Generate a specific function."""
        request = f"Create a function named '{name}'"
        if parameters:
            request += f" with parameters: {', '.join(parameters)}"
        if return_type:
            request += f" that returns {return_type}"
        request += f". Description: {description}"
        
        return self.process(request, language=language)
    
    def generate_class(
        self,
        description: str,
        name: str,
        methods: List[str] = None,
        language: str = None,
    ) -> AgentResponse:
        """Generate a class definition."""
        request = f"Create a class named '{name}'"
        if methods:
            request += f" with methods: {', '.join(methods)}"
        request += f". Description: {description}"
        
        return self.process(request, language=language)


def create_code_gen_agent(repo_name: str) -> CodeGenAgent:
    """Create a code generation agent for a repository."""
    return CodeGenAgent(repo_name)
