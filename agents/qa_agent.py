"""
RepoPilot AI - Q&A Agent

Handles repository question-answering with RAG grounding.
Provides accurate answers with citations.
"""

from typing import Optional

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from agents.base_agent import BaseAgent, AgentResponse
from backend.rag.query_processor import QueryProcessor


class QAAgent(BaseAgent):
    """
    Agent for answering questions about the repository.
    
    Uses RAG retrieval to ground answers in actual code.
    Supports query decomposition for complex questions.
    """
    
    name = "QA Agent"
    description = "Answers questions about the repository based on actual code and documentation"
    
    def __init__(self, repo_name: str):
        """Initialize QA Agent."""
        super().__init__(repo_name)
        self.query_processor = QueryProcessor(repo_name)
    
    def process(
        self,
        request: str,
        auto_decompose: bool = True,
        **kwargs,
    ) -> AgentResponse:
        """
        Process a question about the repository.
        
        Args:
            request: User's question
            auto_decompose: Whether to decompose complex queries
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse with answer and citations
        """
        self.add_to_history("user", request)
        
        # Process query with potential decomposition
        result = self.query_processor.process_query(
            request,
            auto_decompose=auto_decompose,
        )
        
        # Map confidence to response
        if result.confidence == "insufficient":
            return self.safe_refuse(
                "Could not find relevant information in the repository to answer this question"
            )
        
        # Build response
        response = AgentResponse(
            success=True,
            content=result.answer,
            citations=result.citations,
            confidence=result.confidence,
            reasoning=result.reasoning,
            assumptions=result.assumptions,
            limitations=result.limitations,
            metadata={
                "sub_queries": len(result.sub_query_results),
                "was_decomposed": len(result.sub_query_results) > 0,
            },
        )
        
        # Check grounding
        if self.last_context:
            _, warnings = self.check_grounding(result.answer, self.last_context)
            response.warnings = warnings
        
        self.add_to_history("assistant", result.answer)
        
        return response
    
    def ask_simple(self, question: str) -> AgentResponse:
        """Ask a simple question without decomposition."""
        return self.process(question, auto_decompose=False)
    
    def ask_about_file(self, question: str, file_path: str) -> AgentResponse:
        """Ask a question specifically about a file."""
        enhanced_question = f"Regarding the file '{file_path}': {question}"
        
        # Get file-specific context
        context = self.get_context(
            question,
            file_filter=[file_path],
        )
        
        if not context.results:
            return self.safe_refuse(f"File '{file_path}' not found or no relevant content")
        
        # Generate answer
        result = self.llm.generate_with_context(
            query=enhanced_question,
            context=self.format_context_for_prompt(context),
            enable_reasoning=True,
        )
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=context.citations,
            confidence="high" if context.results else "low",
            reasoning=result.get("reasoning"),
        )
    
    def explain_code(self, file_path: str, start_line: int = None, end_line: int = None) -> AgentResponse:
        """Explain code in a specific file or line range."""
        # Get file content
        file_content = self.retriever.get_file_content(file_path)
        
        if not file_content:
            return self.safe_refuse(f"File '{file_path}' not found in indexed repository")
        
        # Extract specific lines if requested
        if start_line and end_line:
            lines = file_content.split("\n")
            if start_line <= len(lines) and end_line <= len(lines):
                code_snippet = "\n".join(lines[start_line-1:end_line])
                context_text = f"### File: {file_path} (Lines {start_line}-{end_line})\n```\n{code_snippet}\n```"
            else:
                return self.safe_refuse(f"Line range {start_line}-{end_line} is out of bounds for {file_path}")
        else:
            context_text = f"### File: {file_path}\n```\n{file_content}\n```"
        
        prompt = f"Explain what this code does, its purpose, and how it works:"
        
        result = self.llm.generate_with_context(
            query=prompt,
            context=context_text,
            enable_reasoning=True,
        )
        
        citation = f"{file_path}:L{start_line}-{end_line}" if start_line else file_path
        
        return AgentResponse(
            success=True,
            content=result["content"],
            citations=[citation],
            confidence="high",
            reasoning=result.get("reasoning"),
        )


def create_qa_agent(repo_name: str) -> QAAgent:
    """Create a QA agent for a repository."""
    return QAAgent(repo_name)
