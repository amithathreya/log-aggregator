import hashlib
import json
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Any

from pydantic import BaseModel, Field, computed_field, model_validator


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class TraceIdSource(str, Enum):
    INCOMING = "incoming"
    GENERATED = "generated"


class Log(BaseModel):
    event_type: Annotated[str, Field(min_length=1)]
    service_name: Annotated[str, Field(min_length=1)]
    log_level: LogLevel
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    )
    trace_id: str | None = Field(default=None)
    trace_id_source: TraceIdSource | None = Field(default=None)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def ensure_trace_id(cls, values: Any) -> Any:
        if not isinstance(values, dict):
            return values

        trace_id = values.get("trace_id")
        if trace_id is None:
            values["trace_id"] = str(uuid.uuid4())
            values["trace_id_source"] = TraceIdSource.GENERATED
            return values

        if isinstance(trace_id, str) and trace_id.strip() == "":
            raise ValueError("trace_id must be a non-empty string")

        values.setdefault("trace_id_source", TraceIdSource.INCOMING)
        return values

    @computed_field
    def log_id(self) -> str:
        payload = {
            "event_type": self.event_type,
            "service_name": self.service_name,
            "log_level": self.log_level,
            "timestamp": self.timestamp,
            "trace_id": self.trace_id,
        }
        serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def to_json(self) -> str:
        return self.model_dump_json()