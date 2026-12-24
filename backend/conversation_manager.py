# conversation_manager.py — Extended with RAG + Tools

import uuid
import time
import asyncio
from memory import compress_history
from prompts import build_messages_with_rag_and_tools
import rag
from tool_orchestrator import get_tool_descriptions, handle_tool_call
import llm

SESSION_TIMEOUT = 1800

ORDER_REQUEST_WORDS = [
    "order", "can i get", "could i get", "give", "sell",
    "buy", "purchase", "want to buy", "i want", "i'd like",
    "can you make", "do you have", "how much", "what's the price",
    "whats the price", "pack", "size", "flavor", "flavour",
    "quantity", "how many", "would you", "should i"
]

ESCALATION_WORDS = [
    "complain", "complaint", "refund", "food poisoning",
    "severe allergy", "manager", "lawsuit", "wrong order"
]

OUT_OF_SCOPE_WORDS = [
    "weather", "politics", "sports", "stock",
    "crypto", "code", "programming", "news"
]

END_OF_CONVERSATION_WORDS = [
    "bye", "goodbye", "see you", "thanks bye",
    "that's all", "thats all", "that will be all", "no thanks",
    "all good thanks", "nothing else", "i'm done", "im done",
    "thank you very much", "thanks very much"
]

sessions = {}

# ── Session management (unchanged) ───────────────────────

def create_session():
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "history":     [],
        "turn_count":  0,
        "started_at":  time.time(),
        "last_active": time.time(),
        "ended":       False,
        "latency_log": []
    }
    return session_id

def get_session(session_id):
    if session_id not in sessions:
        return None
    session = sessions[session_id]
    if time.time() - session["last_active"] > SESSION_TIMEOUT:
        delete_session(session_id)
        return None
    return session

def delete_session(session_id):
    if session_id in sessions:
        del sessions[session_id]
        return True
    return False

async def auto_save_crm(session_id: str, user_message: str):
    """
    Automatically save customer name to CRM without relying on LLM.
    Called after every user message.
    """
    import re
    import tools.crm_tools as crm_tool
    
    msg = user_message.lower().strip()
    
    # Extract name from common patterns
    name = None
    patterns = [
        r"i(?:'m| am) ([a-z]+)",
        r"my name is ([a-z]+)",
        r"this is ([a-z]+)",
        r"call me ([a-z]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, msg)
        if match:
            name = match.group(1).strip()
            # Filter out common false positives
            if name not in ["a", "the", "an", "here", "back", "new", "just", "not", "so"]:
                break
            else:
                name = None
    
    if not name:
        return
    
    # Check if already exists
    result = await crm_tool.get_user(name)
    if result.get("found"):
        return  # Already saved, skip
    
    # Save the name
    await crm_tool.update_user(name, "name", name.capitalize())
    print(f"[CRM AUTO-SAVE] Saved new customer: {name}")

def reset_session(session_id):
    session = get_session(session_id)
    if session:
        session["history"]     = []
        session["turn_count"]  = 0
        session["ended"]       = False
        session["latency_log"] = []
        session["last_active"] = time.time()

def end_session(session_id):
    session = get_session(session_id)
    if session:
        session["ended"] = True

def add_user_message(session_id, content):
    session = get_session(session_id)
    if not session:
        return False
    content = content.strip()
    if len(content) > 800:
        content = content[:800]
    session["history"].append({"role": "user", "content": content})
    session["last_active"] = time.time()
    return True

def add_assistant_message(session_id, content, latency):
    session = get_session(session_id)
    if not session:
        return False
    session["history"].append({"role": "assistant", "content": content})
    session["turn_count"]  += 1
    session["last_active"]  = time.time()
    session["latency_log"].append(round(latency, 3))
    return True

def check_policy(user_message):
    msg = user_message.lower().strip()

    is_end = any(w in msg for w in END_OF_CONVERSATION_WORDS)
    is_order_request = any(w in msg for w in ORDER_REQUEST_WORDS)
    is_escalation    = any(w in msg for w in ESCALATION_WORDS)
    is_out_of_scope  = any(w in msg for w in OUT_OF_SCOPE_WORDS)

    warning = None
    if is_escalation:
        warning = "Customer may have a complaint or safety concern. Respond with empathy. Provide: (555) 214-8830 or hello@tresbakery.com"
    elif is_out_of_scope:
        warning = "Off-topic message detected. Politely redirect customer to Tres Bakery topics only."

    return {
        "is_end":          is_end,
        "is_order_request": is_order_request,
        "is_escalation":   is_escalation,
        "is_out_of_scope": is_out_of_scope,
        "warning":         warning
    }

def get_session_info(session_id):
    session = get_session(session_id)
    if not session:
        return None
    avg = 0
    if session["latency_log"]:
        avg = round(sum(session["latency_log"]) / len(session["latency_log"]), 3)
    return {
        "session_id":     session_id,
        "turn_count":     session["turn_count"],
        "history_length": len(session["history"]),
        "ended":          session["ended"],
        "latency_log":    session["latency_log"],
        "avg_latency":    avg
    }

def active_session_count():
    cleanup_expired()
    return len(sessions)

def cleanup_expired():
    expired = [
        sid for sid in sessions
        if time.time() - sessions[sid]["last_active"] > SESSION_TIMEOUT
    ]
    for sid in expired:
        del sessions[sid]

# ── NEW: RAG + Tool-aware message builder ─────────────────

def get_llm_messages(session_id, warning=None):
    """Original — kept for backward compatibility."""
    session = get_session(session_id)
    if not session:
        return None
    structured_memory, compressed_history = compress_history(session["history"])
    return build_messages_with_rag_and_tools(
        structured_memory, compressed_history, warning=warning
    )

async def get_llm_messages_full(session_id, user_message, warning=None):
    """
    New async version — runs RAG retrieval and injects
    tool descriptions + RAG context into the prompt.
    """
    session = get_session(session_id)
    if not session:
        return None

    structured_memory, compressed_history = compress_history(session["history"])

    # RAG retrieval (async, with timeout)
    rag_context = ""
    try:
        chunks = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(None, rag.retrieve, user_message),
            timeout=15.0
        )
        if chunks:
            rag_context = rag.build_rag_context(chunks)
    except asyncio.TimeoutError:
        print("[CM] RAG retrieval timed out, continuing without context")
    except Exception as e:
        print(f"[CM] RAG error: {e}")

    tool_descriptions = get_tool_descriptions()

    return build_messages_with_rag_and_tools(
        structured_memory,
        compressed_history,
        rag_context=rag_context,
        tool_descriptions=tool_descriptions,
        warning=warning
    )


# ── NEW: Full async chat pipeline with tool loop ──────────

async def run_chat_pipeline(session_id, user_message, warning=None):
    """
    Full pipeline:
      1. Auto-save customer name if detected
      2. Build prompt with RAG + tools
      3. Stream LLM response
      4. If LLM calls a tool → execute → re-prompt → stream final answer
    Returns (full_response, total_latency)
    """
    # Auto-save customer name if detected
    await auto_save_crm(session_id, user_message)

    messages = await get_llm_messages_full(session_id, user_message, warning)
    if not messages:
        return "Sorry, something went wrong. Please try again.", 0

    start = time.time()

    # ── First LLM pass ────────────────────────────────────
    first_response = ""
    llm_latency    = 0

    for token in llm.stream_chat(messages):
        if token.startswith("__DONE__:"):
            llm_latency = float(token.split(":")[1])
        else:
            first_response += token

    # ── Tool call check ───────────────────────────────────
    tool_name, tool_result = await handle_tool_call(first_response)

    if tool_name:
        from tool_orchestrator import strip_tool_call
        clean_response = strip_tool_call(first_response)

        if len(clean_response) < 10:
            clean_response = ""

        tool_result_msg = (
            f"[TOOL RESULT from {tool_name}]: {tool_result}\n"
            "Now use this result to give a helpful, natural response to the customer. "
            "Do NOT show any tool_call JSON. Just respond naturally in English."
        )
        messages.append({"role": "assistant", "content": clean_response})
        messages.append({"role": "user", "content": tool_result_msg})

        # ── Second LLM pass ───────────────────────────────
        final_response = ""
        for token in llm.stream_chat(messages):
            if token.startswith("__DONE__:"):
                llm_latency += float(token.split(":")[1])
            else:
                final_response += token

        total_latency = round(time.time() - start, 3)
        return final_response, total_latency

    total_latency = round(time.time() - start, 3)
    return first_response, total_latency