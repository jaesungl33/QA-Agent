from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
from uuid import UUID


FeatureStatus = Literal["IMPLEMENTED", "PARTIAL", "NOT_FOUND", "UNKNOWN"]


class FeatureEvidence(BaseModel):
    path: str
    summary: str


class FeatureStatusOut(BaseModel):
    id: UUID
    feature_id: UUID
    feature_name: str
    section: Optional[str]
    priority: Optional[str]
    status: FeatureStatus
    evidence: list[FeatureEvidence]
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisOverview(BaseModel):
    total_features: int
    implemented: int
    partial: int
    not_found: int
    unknown: int


class AnalysisRunCreate(BaseModel):
    notes: Optional[str] = None


class AnalysisRunOut(BaseModel):
    id: UUID
    workspace_id: UUID
    version: int
    status: str
    notes: Optional[str]
    created_at: datetime
    created_by: UUID

    class Config:
        from_attributes = True


class AnalysisCurrentResponse(BaseModel):
    analysis_run: AnalysisRunOut
    overview: AnalysisOverview
    features: list[FeatureStatusOut]

