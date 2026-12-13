from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class TaskType(StrEnum):
    SUMMARIZE = "summarize"
    EXTRACT = "extract"
    CLASSIFY = "classify"
    UNKNOWN = "unknown"


class TaskStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskRequest(BaseModel):
    instruction: str = Field(
        min_length=1,
        max_length=2000,
    )
    content: str = Field(
        min_length=1,
        max_length=50000,
    )


class CapabilitiesResponse(BaseModel):
    supported_tasks: list[TaskType]


class HealthResponse(BaseModel):
    status: str


class RouteRequest(BaseModel):
    instruction: str = Field(
        min_length=1,
        max_length=2000,
    )


class RouteResponse(BaseModel):
    task_type: TaskType
    reasoning: str
    execution_time_ms: float = Field(ge=0)


# No queremos que el LLM devuelva texto libre que después
# tengamos que interpretar manualmente.
# Este modelo define el contrato de salida que esperamos del LLM.
class IntentClassification(BaseModel):
    task_type: TaskType
    reasoning: str


class SummaryResult(BaseModel):
    summary: str


class ExtractedField(BaseModel):
    name: str
    value: str | None


class ExtractionResult(BaseModel):
    fields: list[ExtractedField]


class ClassificationResult(BaseModel):
    category: str
    reasoning: str


type TaskResult = SummaryResult | ExtractionResult | ClassificationResult


class TaskResponse(BaseModel):
    task_id: UUID
    task_type: TaskType
    status: TaskStatus
    handler: str | None = None
    result: TaskResult | None = None
    execution_time_ms: float | None = Field(
        default=None,
        ge=0,
    )
