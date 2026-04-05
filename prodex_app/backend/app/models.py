from __future__ import annotations

from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    logs = "logs"
    wiki = "wiki"
    chat = "chat"


class FolderPaths(BaseModel):
    logs_path: str = Field(..., description="Absolute or relative path to log files")
    wiki_path: str = Field(..., description="Absolute or relative path to wiki documents")
    chat_path: str = Field(..., description="Absolute or relative path to slack/teams exports")


class IngestionRequest(BaseModel):
    paths: FolderPaths
    namespace: str = "default"
    clear_namespace: bool = False


class SearchRequest(BaseModel):
    namespace: str = "default"
    query: str
    top_k: int = 8


class AnalysisRequest(BaseModel):
    namespace: str = "default"
    query: str
    include_actions: bool = True


class SearchHit(BaseModel):
    id: str
    score: float
    source_type: SourceType
    path: str
    chunk_text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnalysisSeverity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class RecommendedAction(BaseModel):
    action_id: str
    tool: str
    description: str
    risk: Literal["low", "medium", "high"]
    parameters: dict[str, Any] = Field(default_factory=dict)


class RootCause(BaseModel):
    summary: str
    confidence: float = Field(ge=0, le=1)
    supporting_evidence: list[str] = Field(default_factory=list)


class StructuredAnalysis(BaseModel):
    issue_title: str
    severity: AnalysisSeverity
    service: str
    suspected_root_causes: list[RootCause]
    blast_radius: str
    timeline_summary: str
    user_impact: str
    recommended_actions: list[RecommendedAction] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
    final_recommendation: str


class ToolExecutionRequest(BaseModel):
    tool_name: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class ToolExecutionResponse(BaseModel):
    success: bool
    tool_name: str
    response: dict[str, Any] = Field(default_factory=dict)
    message: str = ""
