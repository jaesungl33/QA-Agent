from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import List
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.analysis import (
    AnalysisRunCreate,
    AnalysisRunOut,
    AnalysisCurrentResponse,
    AnalysisOverview,
    FeatureStatusOut,
    FeatureEvidence
)
from app.models.workspace import WorkspaceMember
from app.models.analysis import AnalysisRun, AnalysisStatus, FeatureImplementationStatus
from app.models.feature import Feature
from app.models.user import User
from app.services.analysis_runner import run_behaviour_analysis
import asyncio

router = APIRouter(prefix="/workspaces/{workspace_id}/analysis", tags=["analysis"])


async def check_workspace_access(
    workspace_id: UUID,
    user: User,
    db: AsyncSession
) -> None:
    result = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user.id
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this workspace"
        )


@router.post("/run", response_model=AnalysisRunOut, status_code=status.HTTP_201_CREATED)
async def run_analysis(
    workspace_id: UUID,
    analysis_data: AnalysisRunCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Get latest version
    result = await db.execute(
        select(func.max(AnalysisRun.version)).where(
            AnalysisRun.workspace_id == workspace_id
        )
    )
    max_version = result.scalar_one()
    next_version = (max_version or 0) + 1
    
    # Create analysis run
    analysis_run = AnalysisRun(
        workspace_id=workspace_id,
        version=next_version,
        status=AnalysisStatus.QUEUED,
        notes=analysis_data.notes,
        created_by=current_user.id
    )
    db.add(analysis_run)
    await db.commit()
    await db.refresh(analysis_run)
    
    # Trigger background analysis task
    asyncio.create_task(run_behaviour_analysis(workspace_id, analysis_run.id, db))
    
    return analysis_run


@router.get("/current", response_model=AnalysisCurrentResponse)
async def get_current_analysis(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Get latest analysis run (excluding FAILED)
    result = await db.execute(
        select(AnalysisRun).where(
            AnalysisRun.workspace_id == workspace_id,
            AnalysisRun.status != AnalysisStatus.FAILED
        ).order_by(desc(AnalysisRun.version)).limit(1)
    )
    analysis_run = result.scalar_one_or_none()
    
    if not analysis_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analysis found for this workspace"
        )
    
    # Get feature statuses
    result = await db.execute(
        select(FeatureImplementationStatus, Feature).join(Feature).where(
            FeatureImplementationStatus.analysis_run_id == analysis_run.id
        )
    )
    status_rows = result.all()
    
    # Build feature statuses
    features = []
    overview_counts = {
        "IMPLEMENTED": 0,
        "PARTIAL": 0,
        "NOT_FOUND": 0,
        "UNKNOWN": 0
    }
    
    for status_row, feature in status_rows:
        evidence = []
        if status_row.evidence:
            for ev in status_row.evidence:
                evidence.append(FeatureEvidence(path=ev.get("path", ""), summary=ev.get("summary", "")))
        
        features.append(FeatureStatusOut(
            id=status_row.id,
            feature_id=feature.id,
            feature_name=feature.name,
            section=feature.section,
            priority=feature.priority,
            status=status_row.status.value,
            evidence=evidence,
            notes=status_row.notes,
            created_at=status_row.created_at
        ))
        
        overview_counts[status_row.status.value] += 1
    
    overview = AnalysisOverview(
        total_features=len(features),
        implemented=overview_counts["IMPLEMENTED"],
        partial=overview_counts["PARTIAL"],
        not_found=overview_counts["NOT_FOUND"],
        unknown=overview_counts["UNKNOWN"]
    )
    
    return AnalysisCurrentResponse(
        analysis_run=AnalysisRunOut.model_validate(analysis_run),
        overview=overview,
        features=features
    )


@router.post("/features/{feature_id}/rerun", response_model=AnalysisRunOut, status_code=status.HTTP_201_CREATED)
async def rerun_feature_analysis(
    workspace_id: UUID,
    feature_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Verify feature exists
    result = await db.execute(
        select(Feature).where(
            Feature.id == feature_id,
            Feature.workspace_id == workspace_id
        )
    )
    feature = result.scalar_one_or_none()
    if not feature:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feature not found"
        )
    
    # Get latest version
    result = await db.execute(
        select(func.max(AnalysisRun.version)).where(
            AnalysisRun.workspace_id == workspace_id
        )
    )
    max_version = result.scalar_one()
    next_version = (max_version or 0) + 1
    
    # Create analysis run with type "FEATURE_ONLY"
    analysis_run = AnalysisRun(
        workspace_id=workspace_id,
        version=next_version,
        status=AnalysisStatus.QUEUED,
        notes=f"FEATURE_ONLY rerun for feature {feature_id}",
        created_by=current_user.id
    )
    db.add(analysis_run)
    await db.commit()
    await db.refresh(analysis_run)
    
    # TODO: Trigger background task for feature-only analysis
    # For now, just create the run record
    
    return analysis_run


@router.delete("/current", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_analysis(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Get latest analysis run
    result = await db.execute(
        select(AnalysisRun).where(
            AnalysisRun.workspace_id == workspace_id,
            AnalysisRun.status != AnalysisStatus.FAILED
        ).order_by(desc(AnalysisRun.version)).limit(1)
    )
    analysis_run = result.scalar_one_or_none()
    
    if not analysis_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analysis found to delete"
        )
    
    # Soft delete: mark as FAILED or delete related records
    # For simplicity, we'll delete the analysis run and cascade will handle related records
    await db.delete(analysis_run)
    await db.commit()
    
    return None

