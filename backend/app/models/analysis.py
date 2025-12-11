from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class AnalysisStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class FeatureImplementationStatusEnum(str, enum.Enum):
    IMPLEMENTED = "IMPLEMENTED"
    PARTIAL = "PARTIAL"
    NOT_FOUND = "NOT_FOUND"
    UNKNOWN = "UNKNOWN"


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    version = Column(Integer, nullable=False)
    status = Column(SQLEnum(AnalysisStatus), nullable=False, default=AnalysisStatus.QUEUED)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Relationships
    workspace = relationship("Workspace", back_populates="analysis_runs")
    creator = relationship("User", backref="analysis_runs")
    feature_statuses = relationship("FeatureImplementationStatus", back_populates="analysis_run", cascade="all, delete-orphan")


class FeatureImplementationStatus(Base):
    __tablename__ = "feature_implementation_statuses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    feature_id = Column(UUID(as_uuid=True), ForeignKey("features.id"), nullable=False)
    analysis_run_id = Column(UUID(as_uuid=True), ForeignKey("analysis_runs.id"), nullable=False)
    status = Column(SQLEnum(FeatureImplementationStatusEnum), nullable=False)
    evidence = Column(JSON, nullable=True)  # List of {path, summary}
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace = relationship("Workspace")
    feature = relationship("Feature", back_populates="implementation_statuses")
    analysis_run = relationship("AnalysisRun", back_populates="feature_statuses")

