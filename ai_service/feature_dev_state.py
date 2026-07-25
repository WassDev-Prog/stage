from typing import TypedDict, Annotated, Sequence
from operator import add
from langchain_core.messages import BaseMessage

class FeatureDevState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add]
    besoin: str  # User's besoin/request
    user_story: str  # PO-generated user story
    prd: str  # Product Requirements Document (PO output)
    title: str  # Short title for the feature
    code_changes: list[dict]  # DEV output: list of {"file_path": str, "content": str}
    github_repo: str  # e.g., "owner/repo"
    github_branch: str
    github_pr_url: str
    validation_status: str  # "pending", "approved", "rejected"
