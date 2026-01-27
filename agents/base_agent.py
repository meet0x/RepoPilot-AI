"""
RepoPilot AI - Base Agent

Base class for all agents with LLM integration and grounding enforcement.

Framework: Google ADK pattern (Agent base class)
Model: nvidia/nemotron-3-nano-30b-a3b:free via OpenRouter
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from ml_models.llm_client import get_llm_client, LLMClient
from backend.rag.retriever import get_retriever, Retriever, RetrievalContext


@dataclass
class AgentResponse:
    """Standardized response from any agent."""
    success: bool
    content: str
    citations: List[str] = field(default_factory=list)
    confidence: str = "medium"  # high, medium, low, insufficient
    reasoning: Optional[str] = None
    assumptions: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return {
            "success": self.success,
            "content": self.content,
            "citations": self.citations,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "assumptions": self.assumptions,
            "limitations": self.limitations,
            "warnings": self.warnings,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }


class BaseAgent(ABC):
    """
    Base class for all RepoPilot agents.
    
    Provides common functionality:
    - LLM access
    - RAG retrieval
    - Grounding enforcement
    - Safe refusal
    """
    
    # Agent identity
    name: str = "BaseAgent"
    description: str = "Base agent class"
    
    def __init__(self, repo_name: str):
        """
        Initialize agent with repository context.
        
        Args:
            repo_name: Name of the indexed repository
        """
        self.repo_name = repo_name
        self.llm: LLMClient = get_llm_client()
        self.retriever: Retriever = get_retriever(repo_name)
        
        # Agent state
        self.conversation_history: List[Dict] = []
        self.last_context: Optional[RetrievalContext] = None
    
    @abstractmethod
    def process(self, request: str, **kwargs) -> AgentResponse:
        """
        Process a request and return a response.
        
        Args:
            request: User request/query
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse with result
        """
        pass
    
    def get_context(
        self,
        query: str,
        top_k: int = 5,
        **kwargs,
    ) -> RetrievalContext:
        """
        Retrieve context from the repository.
        
        Args:
            query: Query to search for
            top_k: Number of results
            **kwargs: Additional retriever arguments
            
        Returns:
            RetrievalContext with relevant code
        """
        context = self.retriever.retrieve_with_context(
            query,
            top_k=top_k,
            **kwargs,
        )
        self.last_context = context
        return context
    
    def check_grounding(
        self,
        response: str,
        context: RetrievalContext,
    ) -> tuple:
        """
        Check if a response is properly grounded in context.
        
        Args:
            response: Generated response
            context: Source context
            
        Returns:
            (is_grounded, warnings) tuple
        """
        warnings = []
        
        # Check if response references content from context
        context_files = set(r.chunk.file_path for r in context.results)
        
        # Simple grounding check: look for file references in response
        mentioned_files = []
        for file_path in context_files:
            if file_path in response or file_path.split("/")[-1] in response:
                mentioned_files.append(file_path)
        
        if not mentioned_files and len(context.results) > 0:
            warnings.append("Response may not be fully grounded in repository content")
        
        # Check for potential hallucination patterns
        hallucination_indicators = [
            "typically", "usually", "in most cases", "generally",
            "I assume", "I believe", "probably", "might be",
        ]
        
        for indicator in hallucination_indicators:
            if indicator.lower() in response.lower():
                warnings.append(f"Response contains uncertainty indicator: '{indicator}'")
                break
        
        is_grounded = len(warnings) == 0
        return is_grounded, warnings
    
    def safe_refuse(self, reason: str) -> AgentResponse:
        """
        Safely refuse to generate when evidence is insufficient.
        
        Args:
            reason: Reason for refusal
            
        Returns:
            AgentResponse with refusal
        """
        return AgentResponse(
            success=False,
            content=f"I cannot complete this request: {reason}",
            confidence="insufficient",
            warnings=[reason],
            assumptions=[],
            limitations=["Insufficient evidence in repository to proceed safely"],
        )
    
    def add_to_history(self, role: str, content: str):
        """Add a message to conversation history."""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        })
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent."""
        return f"""You are {self.name}, part of RepoPilot AI - a repository-grounded engineering assistant.

{self.description}

CRITICAL RULES:
1. ONLY provide information that is grounded in the repository context
2. ALWAYS cite specific files and line numbers when making claims
3. If information is not in the context, clearly state: "I don't have enough information in the repository to answer this"
4. NEVER hallucinate or make up information
5. Be explicit about assumptions and uncertainties
6. If asked to generate code, ensure it follows existing patterns in the repository"""
    
    def format_context_for_prompt(self, context: RetrievalContext) -> str:
        """Format retrieval context for inclusion in prompt."""
        if not context.results:
            return "No relevant code found in the repository."
        
        return context.context_text
