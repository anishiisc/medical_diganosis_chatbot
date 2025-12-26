"""
============================================
LangGraph Orchestrator
============================================
Main agent workflow using LangGraph for orchestration.
"""

import os
import json
from datetime import datetime
from typing import TypedDict, List, Optional, Annotated
from pathlib import Path

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from backend.config import settings
from backend.agents.guardrail_agent import GuardrailAgent
from backend.tools.retriever import MedicalRetriever, get_retriever


# ============================================
# State Definition
# ============================================

class AgentState(TypedDict):
    """State passed between nodes in the graph"""
    query: str
    session_id: str
    chat_history: List[dict]
    guardrail_status: str
    guardrail_message: str
    retrieved_docs: List[dict]
    response: str
    citations: List[dict]
    error: Optional[str]


# ============================================
# Orchestrator Class
# ============================================

class MedicalChatOrchestrator:
    """
    LangGraph-based orchestrator for medical chat.
    
    Workflow:
        1. Guardrail Check - Validate query
        2. Retrieve Documents - Get relevant context
        3. Generate Response - Create answer with citations
    """
    
    SYSTEM_PROMPT = """You are a knowledgeable medical assistant designed to help healthcare professionals.
You provide accurate, evidence-based information about medical diagnosis and prescriptions.

IMPORTANT GUIDELINES:
1. Always base your answers on the provided context from medical documents
2. Cite your sources using [Source: filename, Page: X] format
3. If the information is not in the context, clearly state that
4. Never provide emergency medical advice - direct to emergency services
5. Be precise with drug names, dosages, and interactions
6. Acknowledge uncertainty when appropriate
7. Include relevant warnings or contraindications

CONTEXT FROM MEDICAL DOCUMENTS:
{context}

PREVIOUS CONVERSATION:
{chat_history}

Remember: You are assisting healthcare professionals, so use appropriate medical terminology while remaining clear and accurate."""

    HUMAN_TEMPLATE = """Based on the medical context provided, please answer this question:

{query}

Provide a comprehensive answer with citations to the source documents."""

    def __init__(self):
        """Initialize the orchestrator"""
        self.guardrail = GuardrailAgent()
        self.retriever = get_retriever()
        
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            temperature=0.3  # Slightly creative but mostly factual
        )
        
        # Build the workflow graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("guardrail_check", self._guardrail_check)
        workflow.add_node("retrieve_docs", self._retrieve_docs)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("blocked_response", self._blocked_response)
        workflow.add_node("error_response", self._error_response)
        
        # Set entry point
        workflow.set_entry_point("guardrail_check")
        
        # Add conditional edges from guardrail
        workflow.add_conditional_edges(
            "guardrail_check",
            self._route_after_guardrail,
            {
                "continue": "retrieve_docs",
                "block": "blocked_response",
                "error": "error_response"
            }
        )
        
        # Add edges for normal flow
        workflow.add_edge("retrieve_docs", "generate_response")
        workflow.add_edge("generate_response", END)
        workflow.add_edge("blocked_response", END)
        workflow.add_edge("error_response", END)
        
        # Compile the graph
        return workflow.compile()
    
    def _guardrail_check(self, state: AgentState) -> AgentState:
        """Run guardrail validation on the query"""
        try:
            status, message = self.guardrail.validate_query(state["query"])
            state["guardrail_status"] = status
            state["guardrail_message"] = message
        except Exception as e:
            state["guardrail_status"] = "error"
            state["guardrail_message"] = str(e)
            state["error"] = f"Guardrail error: {e}"
        
        return state
    
    def _route_after_guardrail(self, state: AgentState) -> str:
        """Determine next step based on guardrail result"""
        status = state.get("guardrail_status", "")
        
        if status == "passed":
            return "continue"
        elif status == "error":
            return "error"
        else:  # blocked or clarification_needed
            return "block"
    
    def _retrieve_docs(self, state: AgentState) -> AgentState:
        """Retrieve relevant documents from vector store"""
        try:
            if not self.retriever.is_ready():
                state["error"] = "RAG database not available"
                state["retrieved_docs"] = []
                state["citations"] = []
                return state
            
            # Retrieve documents
            docs = self.retriever.retrieve(
                query=state["query"],
                top_k=settings.retrieval_top_k
            )
            
            state["retrieved_docs"] = docs
            state["citations"] = self.retriever.format_citations(docs)
            
        except Exception as e:
            state["error"] = f"Retrieval error: {e}"
            state["retrieved_docs"] = []
            state["citations"] = []
        
        return state
    
    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate response using LLM with retrieved context"""
        try:
            # Format context from retrieved documents
            if state["retrieved_docs"]:
                context = self.retriever.format_context(state["retrieved_docs"])
            else:
                context = "No relevant documents found in the knowledge base."
            
            # Format chat history
            history_str = ""
            if state["chat_history"]:
                recent_history = state["chat_history"][-6:]  # Last 3 exchanges
                history_str = "\n".join([
                    f"{msg['role'].upper()}: {msg['content']}"
                    for msg in recent_history
                ])
            else:
                history_str = "No previous conversation."
            
            # Create prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", self.SYSTEM_PROMPT),
                ("human", self.HUMAN_TEMPLATE)
            ])
            
            # Generate response
            chain = prompt | self.llm
            
            response = chain.invoke({
                "context": context,
                "chat_history": history_str,
                "query": state["query"]
            })
            
            state["response"] = response.content
            
        except Exception as e:
            state["error"] = f"Generation error: {e}"
            state["response"] = (
                "I apologize, but I encountered an error generating a response. "
                "Please try again or rephrase your question."
            )
        
        return state
    
    def _blocked_response(self, state: AgentState) -> AgentState:
        """Handle blocked or clarification-needed queries"""
        state["response"] = state["guardrail_message"]
        state["citations"] = []
        return state
    
    def _error_response(self, state: AgentState) -> AgentState:
        """Handle error cases"""
        error_msg = state.get("error", "Unknown error occurred")
        state["response"] = (
            f"I encountered an issue processing your request. "
            f"Please try again. Error: {error_msg}"
        )
        state["citations"] = []
        return state
    
    def chat(
        self,
        query: str,
        session_id: str,
        chat_history: Optional[List[dict]] = None
    ) -> dict:
        """
        Process a chat message through the workflow.
        
        Args:
            query: User's message
            session_id: Session identifier
            chat_history: Previous messages in the conversation
            
        Returns:
            dict with response, citations, guardrail_status, guardrail_message
        """
        # Initialize state
        initial_state: AgentState = {
            "query": query,
            "session_id": session_id,
            "chat_history": chat_history or [],
            "guardrail_status": "",
            "guardrail_message": "",
            "retrieved_docs": [],
            "response": "",
            "citations": [],
            "error": None
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        # Return results
        return {
            "response": final_state["response"],
            "citations": final_state["citations"],
            "guardrail_status": final_state["guardrail_status"],
            "guardrail_message": final_state.get("guardrail_message", "")
        }


# ============================================
# Singleton Instance
# ============================================

_orchestrator_instance: Optional[MedicalChatOrchestrator] = None


def get_orchestrator() -> MedicalChatOrchestrator:
    """Get or create singleton orchestrator instance"""
    global _orchestrator_instance
    
    if _orchestrator_instance is None:
        _orchestrator_instance = MedicalChatOrchestrator()
    
    return _orchestrator_instance
