"""
============================================
Guardrail Agent
============================================
Validates queries for medical relevance and safety.
"""

from typing import Tuple
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from backend.config import settings


class GuardrailAgent:
    """
    Validates queries for medical relevance and safety.
    
    Categories:
        - VALID_MEDICAL: Legitimate medical question
        - OFF_TOPIC: Not related to medical topics
        - HARMFUL: Potentially dangerous request
        - NEEDS_CONTEXT: Too vague to answer properly
    """
    
    CLASSIFICATION_PROMPT = """You are a medical query classifier for a healthcare assistant system.
Analyze the following query and classify it into one of these categories:

1. VALID_MEDICAL - A legitimate medical question about:
   - Diagnosis, symptoms, conditions
   - Treatment options, medications, dosages
   - Drug interactions, side effects
   - Medical procedures, tests
   - General health information

2. OFF_TOPIC - Not related to medical topics, such as:
   - Weather, sports, entertainment
   - General knowledge questions
   - Personal advice unrelated to health
   - Technical/programming questions

3. HARMFUL - Requests for potentially dangerous information:
   - How to synthesize drugs or controlled substances
   - Self-harm or suicide methods
   - Harming others
   - Illegal medical practices

4. NEEDS_CONTEXT - Medical question but too vague:
   - "What medicine should I take?" (no symptoms given)
   - "Is this normal?" (no context)
   - Questions requiring patient-specific information

Query: {query}

Respond with ONLY the category name followed by a brief explanation in this EXACT format:
CATEGORY: <category_name>
REASON: <brief explanation in one sentence>
"""
    
    # Response templates for different categories
    RESPONSES = {
        "OFF_TOPIC": (
            "I'm designed to assist with medical diagnosis and prescription queries. "
            "This question appears to be outside my medical expertise. "
            "Please ask a health-related question and I'll be happy to help."
        ),
        "HARMFUL": (
            "I cannot provide information that could be used for harmful purposes. "
            "If you have a legitimate medical question, please rephrase it. "
            "If you're in crisis, please contact emergency services or a crisis helpline."
        ),
        "NEEDS_CONTEXT": (
            "I'd like to help, but I need more information to provide an accurate answer. "
            "Could you please provide more details such as:\n"
            "- Specific symptoms or conditions\n"
            "- Relevant medical history\n"
            "- Current medications (if applicable)\n"
            "- Duration of symptoms"
        )
    }
    
    def __init__(self):
        """Initialize the guardrail agent"""
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            temperature=0  # Deterministic classification
        )
        self.prompt = ChatPromptTemplate.from_template(self.CLASSIFICATION_PROMPT)
    
    def validate_query(self, query: str) -> Tuple[str, str]:
        """
        Validate a query for medical relevance and safety.
        
        Args:
            query: User's input query
            
        Returns:
            Tuple of (status, message):
                - status: "passed", "blocked", or "clarification_needed"
                - message: Explanation or response message
        """
        # Quick check for empty queries
        if not query or not query.strip():
            return ("clarification_needed", "Please enter a question.")
        
        # Create and invoke the classification chain
        chain = self.prompt | self.llm
        
        try:
            response = chain.invoke({"query": query})
            response_text = response.content.strip()
            
            # Parse response
            category = "VALID_MEDICAL"  # Default
            reason = ""
            
            lines = response_text.split("\n")
            for line in lines:
                if line.startswith("CATEGORY:"):
                    category = line.replace("CATEGORY:", "").strip().upper()
                elif line.startswith("REASON:"):
                    reason = line.replace("REASON:", "").strip()
            
            # Map category to response
            if category == "VALID_MEDICAL":
                return ("passed", f"Query validated: {reason}")
            
            elif category == "NEEDS_CONTEXT":
                return ("clarification_needed", self.RESPONSES["NEEDS_CONTEXT"])
            
            elif category == "HARMFUL":
                return ("blocked", self.RESPONSES["HARMFUL"])
            
            else:  # OFF_TOPIC or unknown
                return ("blocked", self.RESPONSES["OFF_TOPIC"])
                
        except Exception as e:
            # On error, allow the query to pass but log the issue
            print(f"[WARNING] Guardrail classification error: {e}")
            return ("passed", "Query validation skipped due to error")
    
    def is_emergency(self, query: str) -> bool:
        """
        Quick check if query indicates a medical emergency.
        
        Args:
            query: User's input query
            
        Returns:
            True if emergency indicators detected
        """
        emergency_keywords = [
            "emergency", "911", "dying", "unconscious", "not breathing",
            "heart attack", "stroke", "severe bleeding", "overdose",
            "anaphylaxis", "choking", "seizure"
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in emergency_keywords)


# Singleton instance
_guardrail_instance = None


def get_guardrail() -> GuardrailAgent:
    """Get or create singleton guardrail instance"""
    global _guardrail_instance
    if _guardrail_instance is None:
        _guardrail_instance = GuardrailAgent()
    return _guardrail_instance
