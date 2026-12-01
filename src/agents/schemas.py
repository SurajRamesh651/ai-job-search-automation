from pydantic import BaseModel, Field
from typing import List


class JobAnalysis(BaseModel):

    company: str = Field(
        description="Company offering the job"
    )

    role: str = Field(
        description="Job title"
    )

    location: str = Field(
        description="Job location"
    )

    match_score: int = Field(
        ge=0,
        le=100,
        description="Candidate job fit score between 0 and 100"
    )

    matching_skills: List[str] = Field(
        description="Skills matching the job requirements"
    )

    missing_skills: List[str] = Field(
        description="Required skills not evidenced in the resume"
    )

    relevant_experience: List[str] = Field(
        description="Relevant experience supported by the candidate profile"
    )

    recommendation: str = Field(
        description="APPLY, CONSIDER or SKIP"
    )

    reasoning: str = Field(
        description="Explanation supporting the recommendation"
    )


class JobAnalysisReport(BaseModel):

    analyses: List[JobAnalysis] = Field(
        description="Analysis of individual job listings"
    )