from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver


# 1. Define the graph state
class LeaveState(TypedDict, total=False):
    employee_id: int
    leave_days: int
    leave_balance: int
    recommendation: str
    approved: bool
    manager_comment: str
    status: str


# 2. Check employee leave balance
def check_leave(state: LeaveState):
    leave_balance = 12
    requested_days = state["leave_days"]

    if requested_days <= leave_balance:
        recommendation = "Approve"
    else:
        recommendation = "Reject"

    return {
        "leave_balance": leave_balance,
        "recommendation": recommendation,
    }


# 3. Pause and ask for human approval
def human_review(state: LeaveState):
    decision = interrupt({
        "message": "Manager approval required",
        "employee_id": state["employee_id"],
        "requested_days": state["leave_days"],
        "leave_balance": state["leave_balance"],
        "recommendation": state["recommendation"],
        "question": "Approve or reject this leave request?"
    })

    # This code runs when the graph resumes
    return {
        "approved": decision["approved"],
        "manager_comment": decision.get("comment", ""),
    }


# 4. Process the human decision
def process_decision(state: LeaveState):
    if state["approved"]:
        return {
            "status": "Leave approved"
        }

    return {
        "status": "Leave rejected"
    }


# 5. Route based on human decision
def route_decision(state: LeaveState):
    if state["approved"]:
        return "process_decision"

    return "process_decision"


# 6. Build the graph
builder = StateGraph(LeaveState)

builder.add_node("check_leave", check_leave)
builder.add_node("human_review", human_review)
builder.add_node("process_decision", process_decision)

builder.add_edge(START, "check_leave")
builder.add_edge("check_leave", "human_review")
builder.add_edge("human_review", "process_decision")
builder.add_edge("process_decision", END)


# 7. Add checkpointing
checkpointer = InMemorySaver()

graph = builder.compile(checkpointer=checkpointer)


# 8. Start the workflow
config = {
    "configurable": {
        "thread_id": "leave-request-101"
    }
}

initial_state = {
    "employee_id": 101,
    "leave_days": 3,
}

result = graph.invoke(initial_state, config=config)

# The workflow is now paused.
print("Workflow paused:")
print(result["__interrupt__"])



# Manager's decision
manager_decision = {
    "approved": True,
    "comment": "Approved. Enjoy your leave."
}

# Resume the paused workflow
result = graph.invoke(
    Command(resume=manager_decision),
    config=config,
)

print("Final workflow state:")
print(result)
