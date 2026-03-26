from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.state import ProductDiscoveryState

from app.nodes.router_node import router_node, route_decision
from app.nodes.clarification_node import clarification_node
from app.nodes.web_search_node import web_search_node
from app.nodes.filtration_node import filtration_node
from app.nodes.product_format_node import product_format_node
from app.nodes.response_node import response_node


def clarify_decision(state):
    """After clarification: if preferences missing → stop, else → search."""
    if state.get("needs_clarification"):
        return "end"
    return "search"


graph = StateGraph(ProductDiscoveryState)

graph.add_node("router", router_node)
graph.add_node("clarify", clarification_node)
graph.add_node("search", web_search_node)
graph.add_node("filter", filtration_node)
graph.add_node("format", product_format_node)
graph.add_node("response", response_node)

graph.set_entry_point("router")

# Conditional routing: product queries → clarify, others → response
graph.add_conditional_edges("router", route_decision, {
    "clarify": "clarify",
    "search": "search",
    "response": "response",
})

# After clarification: missing prefs → end (ask user), all present → search
graph.add_conditional_edges("clarify", clarify_decision, {
    "end": END,
    "search": "search",
})

graph.add_edge("search", "filter")
graph.add_edge("filter", "format")
graph.add_edge("format", "response")
graph.add_edge("response", END)

memory = MemorySaver()
app_graph = graph.compile(checkpointer=memory)