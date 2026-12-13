from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

# 1. Define the workflow state
class PostState(TypedDict, total=False):
    post: str
    approved: bool
    status: str


# 2. Generate a LinkedIn post
def generate_post(state: PostState):
    post = (
        "Human-in-the-Loop allows AI applications "
        "to work with human approval. "
        "It combines AI automation with human control."
    )

    print("\nAI generated this post:")
    print(post)

    return {"post": post}


# 3. Ask the human for approval
def human_review(state: PostState):

    # Pause the workflow and send the post to the human
    decision = interrupt({
        "message": "Do you want to publish this post?",
        "post": state["post"]
    })

    # This code runs after the workflow resumes
    return {"approved": decision}


# 4. Publish the post
def publish_post(state: PostState):
    print("\nPublishing the post...")

    return {"status": "Post published successfully"}


# 5. Handle rejection
def reject_post(state: PostState):
    print("\nThe post was rejected.")

    return {"status": "Post rejected"}


# 6. Decide which node to execute
def route_decision(state: PostState):
    if state["approved"]:
        return "publish"

    return "reject"


# 7. Create the graph
builder = StateGraph(PostState)

builder.add_node("generate", generate_post)
builder.add_node("human_review", human_review)
builder.add_node("publish", publish_post)
builder.add_node("reject", reject_post)

builder.add_edge(START, "generate")
builder.add_edge("generate", "human_review")

builder.add_conditional_edges(
    "human_review",
    route_decision,
    {
        "publish": "publish",
        "reject": "reject"
    }
)

builder.add_edge("publish", END)
builder.add_edge("reject", END)


# 8. Add a checkpointer
checkpointer = InMemorySaver()

graph = builder.compile(checkpointer=checkpointer)


# 9. Start the workflow
config = {
    "configurable": {
        "thread_id": "linkedin-post-1"
    }
}

print("Starting workflow...")

result = graph.invoke(
    {},
    config=config
)


# 10. Get the human's decision
if "__interrupt__" in result:

    print("\nWorkflow paused.")
    print("Waiting for human approval...")

    # Get the post that needs approval
    post = result["__interrupt__"][0].value["post"]

    print("\nPost for review:")
    print(post)

    # Ask the human for input
    answer = input("\nApprove this post? (yes/no): ")

    approved = answer.strip().lower() == "yes"

    # 11. Resume the same workflow
    result = graph.invoke(
        Command(resume=approved),
        config=config
    )

    print("\nFinal result:")
    print(result)
