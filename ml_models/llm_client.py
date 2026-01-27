"""
RepoPilot AI - LLM Client

OpenRouter API client for nvidia/nemotron-3-nano-30b-a3b:free model.
Handles all LLM interactions with reasoning mode support.

Framework: OpenAI SDK (compatible with OpenRouter)
Model: nvidia/nemotron-3-nano-30b-a3b:free via OpenRouter
"""

from typing import Optional, List, Dict, Any
from openai import OpenAI
import json

import sys
sys.path.append(str(__file__).rsplit("\\", 2)[0])

from config.settings import OpenRouterConfig


class LLMClient:
    """
    Client for interacting with nvidia/nemotron-3-nano-30b-a3b:free via OpenRouter.
    
    This client wraps the OpenAI SDK configured for OpenRouter's API endpoint.
    It supports reasoning mode for complex queries.
    """
    
    def __init__(self):
        """Initialize the LLM client with OpenRouter configuration."""
        OpenRouterConfig.validate()
        
        print(f"DEBUG: LLM Client Init")
        print(f"DEBUG: Base URL: {OpenRouterConfig.BASE_URL}")
        key = OpenRouterConfig.API_KEY
        print(f"DEBUG: API Key: {key[:5]}...{key[-4:] if key else 'None'}")
        
        self.client = OpenAI(
            base_url=OpenRouterConfig.BASE_URL,
            api_key=OpenRouterConfig.API_KEY,
        )
        self.model = OpenRouterConfig.MODEL
        self.max_tokens = OpenRouterConfig.MAX_TOKENS
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        enable_reasoning: bool = True,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The user prompt/query
            system_prompt: Optional system prompt for context
            enable_reasoning: Enable reasoning mode for step-by-step thinking
            temperature: Sampling temperature (0.0 - 1.0)
            max_tokens: Maximum tokens in response
            
        Returns:
            Dict containing 'content', 'reasoning' (if enabled), and 'usage'
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        extra_body = {}
        if enable_reasoning:
            extra_body["reasoning"] = {"enabled": True}
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens or self.max_tokens,
            extra_body=extra_body if extra_body else None,
        )
        
        choice = response.choices[0]
        result = {
            "content": choice.message.content,
            "reasoning": getattr(choice.message, "reasoning_details", None),
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            } if response.usage else None,
        }
        
        return result
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        enable_reasoning: bool = True,
        temperature: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Multi-turn chat with conversation history.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            enable_reasoning: Enable reasoning mode
            temperature: Sampling temperature
            
        Returns:
            Dict containing response and metadata
        """
        extra_body = {}
        if enable_reasoning:
            extra_body["reasoning"] = {"enabled": True}
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=self.max_tokens,
            extra_body=extra_body if extra_body else None,
        )
        
        choice = response.choices[0]
        return {
            "content": choice.message.content,
            "reasoning": getattr(choice.message, "reasoning_details", None),
            "role": choice.message.role,
        }
    
    def generate_with_context(
        self,
        query: str,
        context: str,
        system_prompt: Optional[str] = None,
        enable_reasoning: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate response with repository context (RAG pattern).
        
        Args:
            query: User's question
            context: Retrieved repository context (code snippets, docs)
            system_prompt: Optional additional system instructions
            enable_reasoning: Enable reasoning mode
            
        Returns:
            Dict containing grounded response
        """
        base_system = """You are RepoPilot AI, a repository-grounded engineering assistant.

CRITICAL RULES:
1. ONLY answer based on the provided repository context
2. ALWAYS cite specific files when making claims
3. If information is not in the context, say "I don't have enough information in the repository to answer this"
4. NEVER hallucinate or make up information
5. Be explicit about assumptions and uncertainties"""
        
        if system_prompt:
            base_system = f"{base_system}\n\n{system_prompt}"
        
        full_prompt = f"""### Repository Context ###
{context}

### User Question ###
{query}

### Instructions ###
Answer the question based ONLY on the repository context above.
Cite specific files and line numbers when possible.
If the context doesn't contain enough information, clearly state that."""
        
        return self.generate(
            prompt=full_prompt,
            system_prompt=base_system,
            enable_reasoning=enable_reasoning,
        )


# Singleton instance
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Get or create the global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
