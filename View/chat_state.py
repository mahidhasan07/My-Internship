"""Chat sessions kept in the browser session (like the chat list in ChatGPT or Claude).

Nothing is written to disk: on a public website every visitor only sees their own chats, and they
disappear when the tab is closed. `state` is st.session_state (or any dict in tests).
"""
import time
import uuid

TITLE_LENGTH = 38


def ensure(state) -> None:
    if "chats" not in state:
        state["chats"] = {}
    if not state.get("current_chat") or state["current_chat"] not in state["chats"]:
        new_chat(state)


def new_chat(state) -> str:
    """Start an empty chat, reusing the current one if it is still empty."""
    current = state.get("current_chat")
    if current and current in state.get("chats", {}) and not state["chats"][current]["messages"]:
        return current
    chat_id = uuid.uuid4().hex[:10]
    now = time.time()
    state.setdefault("chats", {})[chat_id] = {"title": "New chat", "messages": [], "created": now, "updated": now}
    state["current_chat"] = chat_id
    return chat_id


def current(state) -> dict:
    ensure(state)
    return state["chats"][state["current_chat"]]


def switch(state, chat_id) -> None:
    if chat_id in state.get("chats", {}):
        state["current_chat"] = chat_id


def add_message(state, role, content, reply=None) -> None:
    chat = current(state)
    message = {"role": role, "content": content}
    if reply is not None:
        message["reply"] = reply
    chat["messages"].append(message)
    chat["updated"] = time.time()
    if role == "user" and chat["title"] == "New chat":
        chat["title"] = title_for(content)


def delete(state, chat_id) -> None:
    state.get("chats", {}).pop(chat_id, None)
    if state.get("current_chat") == chat_id:
        remaining = list_chats(state)
        state["current_chat"] = remaining[0][0] if remaining else None
    ensure(state)


def list_chats(state) -> list[tuple[str, dict]]:
    """Chats that have messages, most recently used first."""
    chats = [(cid, c) for cid, c in state.get("chats", {}).items() if c["messages"]]
    return sorted(chats, key=lambda x: -x[1]["updated"])


def title_for(text: str) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= TITLE_LENGTH else text[: TITLE_LENGTH - 1].rstrip() + "…"


def history(state, turns) -> list[dict]:
    """The last few turns, as the backend expects them (with the guide shown, for "I'm stuck, what next?")."""
    out = []
    for m in current(state)["messages"]:
        item = {"role": m["role"], "content": m["content"]}
        if m.get("reply", {}).get("guide_id"):
            item["guide_id"] = m["reply"]["guide_id"]
        out.append(item)
    return out[-2 * turns:]


def export_text(state) -> str:
    """The current chat as plain text, for the Save button."""
    chat = current(state)
    lines = [f"Sonali Bank AI Assistant - {chat['title']}", time.strftime("Saved %Y-%m-%d %H:%M"), ""]
    for m in chat["messages"]:
        lines.append(("You: " if m["role"] == "user" else "Assistant: ") + m["content"])
        for s in (m.get("reply") or {}).get("sources") or []:
            lines.append(f"   Source: {s.get('title', '')} {s.get('url', '')}".rstrip())
        lines.append("")
    return "\n".join(lines)
