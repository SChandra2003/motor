from langgraph.graph import StateGraph, START, END

from knowledgehub.workflows.state import AgentState
from knowledgehub.agents.policy_specialist import policy_specialist
from knowledgehub.agents.evidence_specialist import evidence_specialist


def supervisor(state: AgentState):

    question = state["request"].lower()

    policy_keywords = ["policy", "coverage", "covered", "exclusion"]
    evidence_keywords = ["evidence", "document", "photo", "photograph"]

    needs_policy = any(word in question for word in policy_keywords)
    needs_evidence = any(word in question for word in evidence_keywords)

    if needs_policy and needs_evidence:
        worker = "both"
    elif needs_evidence:
        worker = "evidence"
    else:
        worker = "policy"

    return {"selected_worker": worker}


def route_worker(state: AgentState):
    return state["selected_worker"]


def merge_results(state: AgentState):

    worker = state["selected_worker"]

    if worker == "policy":
        response = state["policy_result"]["answer"]

    elif worker == "evidence":
        response = state["evidence_result"]["answer"]

    else:
        response = (
            "Policy Assessment:\n"
            + state["policy_result"]["answer"]
            + "\n\nEvidence Assessment:\n"
            + state["evidence_result"]["answer"]
        )

    return {"response": response}


builder = StateGraph(AgentState)

builder.add_node("supervisor", supervisor)
builder.add_node("policy_specialist", policy_specialist)
builder.add_node("evidence_specialist", evidence_specialist)
builder.add_node("merge_results", merge_results)

builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route_worker,
    {
        "policy": "policy_specialist",
        "evidence": "evidence_specialist",
        "both": "policy_specialist"
    }
)

builder.add_conditional_edges(
    "policy_specialist",
    lambda state: (
        "evidence_specialist"
        if state["selected_worker"] == "both"
        else "merge_results"
    ),
    {
        "evidence_specialist": "evidence_specialist",
        "merge_results": "merge_results"
    }
)

builder.add_edge("evidence_specialist", "merge_results")
builder.add_edge("merge_results", END)

supervisor_graph = builder.compile()
