from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage
from knowledgehub.workflows.state import AgentState
from knowledgehub.agents.tool_agent import llm_with_tools, tools
from langchain_core.messages import AIMessage, ToolMessage

MAX_STEPS = 5


def agent_node(state: AgentState):

    messages = state["messages"]

    tool_rounds = sum(
        1 for message in messages
        if isinstance(message, AIMessage) and message.tool_calls
    )

    if tool_rounds >= MAX_STEPS:
        response = AIMessage(
            content="Maximum agent steps reached."
        )
    else:
        response = llm_with_tools.invoke([SystemMessage(content="""
    You are a motor insurance claims assistant.

    Follow these rules:
    1. Answer only what the user asks.
    2. Use tools for claim, policy, and repair information.
    3. Base claim-specific answers only on tool results.
    4. Never invent information.
    5. Use INR (₹) for monetary amounts.
    6. Do not suggest additional steps unless requested.
    7. Keep responses concise and factual.
    8. Clearly state when information is unavailable.
    """),*messages])

    return {
        "messages": [response]
    }


def route_agent(state: AgentState):

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return "end"

graph = StateGraph(AgentState)

graph.add_node("agent", agent_node)
graph.add_node("tools", ToolNode(tools,handle_tool_errors=True))

graph.add_edge(START, "agent")

graph.add_conditional_edges(
    "agent",
    route_agent,
    {
        "tools": "tools",
        "end": END
    }
)

graph.add_edge("tools", "agent")

app = graph.compile()