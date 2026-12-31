
import re
import json
import logging
import time

from app.llm_service import ask_llm
from app.tools.tool_router import route_tool
from app.correlation_context import get_correlation_id
from app.services.audit_service import insert_audit_event


logger = logging.getLogger("oracle_fusion_ai_agent")


# ==========================================
# SQLITE AUDIT HELPER
# ==========================================

def persist_agent_audit(
    event_type: str,
    outcome: str,
    message: str = None
):

    try:

        insert_audit_event(
            event_type=event_type,
            outcome=outcome,
            correlation_id=get_correlation_id(),
            category="AGENT",
            message=message
        )

    except Exception:

        logger.exception(
            "AGENT_AUDIT_PERSISTENCE_FAILED | Event: %s",
            event_type
        )


# ==========================================
# INTENT IDENTIFICATION
# ==========================================

def identify_intent(user_question: str) -> dict:

    question = user_question.strip()
    text = question.lower()

    if not question:
        raise ValueError("Question cannot be empty")

    # STEP 1: Invoice identification

    invoice_match = re.search(
        r"\bINV[-_]?\d+[A-Z0-9]*\b",
        question,
        re.IGNORECASE
    )

    if invoice_match:
        return {
            "intent": "invoice_lookup",
            "entity_type": "invoice",
            "entity_id": invoice_match.group().upper()
        }

    # STEP 2: Payment identification

    payment_match = re.search(
        r"\bPAY[-_]?\d+[A-Z0-9]*\b",
        question,
        re.IGNORECASE
    )

    if payment_match:
        return {
            "intent": "payment_lookup",
            "entity_type": "payment",
            "entity_id": payment_match.group().upper()
        }

    # STEP 3: Supplier identification

    supplier_match = re.search(
        r"\bsupplier\s+([A-Z0-9_-]+)",
        question,
        re.IGNORECASE
    )

    if supplier_match:
        return {
            "intent": "supplier_lookup",
            "entity_type": "supplier",
            "entity_id": supplier_match.group(1).upper()
        }

    # STEP 4: General question

    general_keywords = [
        "explain",
        "what is",
        "how does",
        "describe",
        "tell me about",
        "difference between"
    ]

    if any(keyword in text for keyword in general_keywords):
        return {
            "intent": "general_question",
            "entity_type": None,
            "entity_id": None
        }

    # STEP 5: LLM fallback

    logger.info(
        "AGENT_LLM_INVOKED | Purpose: Intent classification fallback"
    )

    prompt = f"""
You are an enterprise Oracle Fusion AI assistant.

Classify this request into one of these intents:

general_question
unsupported

Return only one JSON object.

Format:
{{
    "intent": "general_question",
    "entity_type": null,
    "entity_id": null
}}

Do not invent business identifiers.

User request: {question}
"""

    response = ask_llm(prompt)

    try:

        result = json.loads(response)

        intent = result.get("intent")

        if intent not in ["general_question", "unsupported"]:
            raise ValueError("Invalid intent")

        return {
            "intent": intent,
            "entity_type": None,
            "entity_id": None
        }

    except (ValueError, TypeError, json.JSONDecodeError):

        logger.warning(
            "AGENT_INTENT_CLASSIFICATION_FAILED | Invalid LLM response"
        )

        return {
            "intent": "unsupported",
            "entity_type": None,
            "entity_id": None
        }


# ==========================================
# CONVERSATIONAL AGENT ORCHESTRATION
# ==========================================

def process_question(user_question: str) -> dict:

    start_time = time.perf_counter()

    logger.info(
        "AGENT_REQUEST_RECEIVED | Question length: %s",
        len(user_question) if isinstance(user_question, str) else 0
    )

    persist_agent_audit(
        event_type="AGENT_REQUEST_RECEIVED",
        outcome="STARTED",
        message="AI Agent request received"
    )

    try:

        # STEP 1: Identify user intent

        decision = identify_intent(user_question)

        logger.info(
            "AGENT_INTENT_IDENTIFIED | Intent: %s | Entity Type: %s | Entity ID: %s",
            decision["intent"],
            decision.get("entity_type"),
            decision.get("entity_id")
        )

        persist_agent_audit(
            event_type="AGENT_INTENT_IDENTIFIED",
            outcome="SUCCESS",
            message=f"Intent identified: {decision['intent']}"
        )

        # STEP 2: Handle general questions using LLM

        if decision["intent"] == "general_question":

            logger.info(
                "AGENT_LLM_INVOKED | Purpose: Generate general answer"
            )

            answer = ask_llm(user_question)

            result = {
                "success": True,
                "intent": "general_question",
                "response": answer
            }

        # STEP 3: Execute business tools

        else:

            logger.info(
                "AGENT_TOOL_SELECTED | Tool routing intent: %s",
                decision["intent"]
            )

            persist_agent_audit(
                event_type="AGENT_TOOL_SELECTED",
                outcome="SUCCESS",
                message=f"Tool selected: {decision['intent']}"
            )

            result_from_tool = route_tool(decision)

            logger.info(
                "AGENT_TOOL_COMPLETED | Intent: %s | Success: %s",
                decision["intent"],
                result_from_tool.get("success", False)
            )

            persist_agent_audit(
                event_type="AGENT_TOOL_COMPLETED",
                outcome=(
                    "SUCCESS"
                    if result_from_tool.get("success", False)
                    else "FAILURE"
                ),
                message=f"Tool completed: {decision['intent']}"
            )

            # STEP 4: Return structured response

            result = {
                "success": result_from_tool.get("success", False),
                "intent": decision["intent"],
                "entity_id": decision.get("entity_id"),
                "response": result_from_tool
            }

        # STEP 5: Record execution duration

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "AGENT_EXECUTION_COMPLETED | Intent: %s | Success: %s | Duration: %s ms",
            result.get("intent"),
            result.get("success"),
            execution_time
        )

        persist_agent_audit(
            event_type="AGENT_EXECUTION_COMPLETED",
            outcome=(
                "SUCCESS"
                if result.get("success")
                else "FAILURE"
            ),
            message=(
                f"Intent: {result.get('intent')} | "
                f"Duration: {execution_time} ms"
            )
        )

        return result

    except Exception:

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "AGENT_EXECUTION_FAILED | Duration: %s ms",
            execution_time
        )

        persist_agent_audit(
            event_type="AGENT_EXECUTION_FAILED",
            outcome="FAILURE",
            message=f"Agent execution failed after {execution_time} ms"
        )

        raise
