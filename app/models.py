from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Role(str, Enum):
    ADMIN = "admin"
    ANALYST = "analyst"


class Portal(str, Enum):
    CLIENT = "client"
    PWC = "pwc"


class WorkflowType(str, Enum):
    INVOICE_EXTRACTION = "invoice_extraction"
    CONTRACT_EXTRACTION = "contract_extraction"
    PAYMENT_BATCH = "payment_batch"
    INVENTORY_EXTRACTION = "inventory_extraction"


WORKFLOW_LABELS = {
    WorkflowType.INVOICE_EXTRACTION: "Invoice extraction (shared mailbox)",
    WorkflowType.CONTRACT_EXTRACTION: "REM contract extraction",
    WorkflowType.PAYMENT_BATCH: "Payment batch → SAP",
    WorkflowType.INVENTORY_EXTRACTION: "Purchased inventory extraction",
}

WORKFLOW_LABELS_STR = {k.value: v for k, v in WORKFLOW_LABELS.items()}


class User(BaseModel):
    username: str
    password: str
    role: Role
    display_name: str


class SessionUser(BaseModel):
    username: str
    role: Role
    portal: Portal
    display_name: str


class WorkflowDefinition(BaseModel):
    id: str
    workflow_type: WorkflowType
    name: str
    description: str = ""
    diagram: dict[str, Any] = Field(default_factory=dict)
    active: bool = True
    updated_at: str = ""


class InvoiceRecord(BaseModel):
    id: str
    source_mailbox: str
    file_name: str
    format: str
    vendor: str
    invoice_number: str
    invoice_date: str
    amount: float
    currency: str
    cost_center: str
    gl_account: str
    status: str
    extracted_fields: dict[str, Any] = Field(default_factory=dict)


class ContractRecord(BaseModel):
    id: str
    file_name: str
    lessee: str
    lessor: str
    start_date: str
    end_date: str
    monthly_payment: float
    currency: str
    rem_type: str
    status: str
    extracted_fields: dict[str, Any] = Field(default_factory=dict)


class PaymentBatch(BaseModel):
    id: str
    batch_name: str
    line_count: int
    total_amount: float
    currency: str
    status: str
    sap_upload_id: str | None = None
    created_at: str = ""


class InventoryRecord(BaseModel):
    id: str
    description: str
    purchase_date: str
    cost: float
    currency: str
    useful_life_months: int
    amortization_method: str
    status: str
    sap_asset_id: str | None = None
