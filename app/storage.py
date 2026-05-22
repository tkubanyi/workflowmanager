import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.config import DATA_DIR
from app.models import (
    ContractRecord,
    InventoryRecord,
    InvoiceRecord,
    PaymentBatch,
    WorkflowDefinition,
    WorkflowType,
)

WORKFLOWS_FILE = DATA_DIR / "workflows.json"
INVOICES_FILE = DATA_DIR / "invoices.json"
CONTRACTS_FILE = DATA_DIR / "contracts.json"
PAYMENTS_FILE = DATA_DIR / "payments.json"
INVENTORY_FILE = DATA_DIR / "inventory.json"
RPA_LOG_FILE = DATA_DIR / "rpa_jobs.json"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _read_json(path: Path, default: list | dict) -> list | dict:
    _ensure_data_dir()
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, data: list | dict) -> None:
    _ensure_data_dir()
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def seed_if_empty() -> None:
    _ensure_data_dir()
    if not WORKFLOWS_FILE.exists():
        default_diagram = {
            "drawflow": {
                "Home": {
                    "data": {
                        "1": {
                            "id": 1,
                            "name": "start",
                            "data": {"label": "Shared mailbox"},
                            "class": "start",
                            "html": "<div class='node-start'>Shared mailbox</div>",
                            "typenode": False,
                            "inputs": {},
                            "outputs": {"output_1": {"connections": [{"node": "2", "output": "input_1"}]}},
                            "pos_x": 80,
                            "pos_y": 120,
                        },
                        "2": {
                            "id": 2,
                            "name": "process",
                            "data": {"label": "OCR / AI extract"},
                            "class": "process",
                            "html": "<div class='node-process'>OCR / AI extract</div>",
                            "typenode": False,
                            "inputs": {"input_1": {"connections": [{"node": "1", "input": "output_1"}]}},
                            "outputs": {"output_1": {"connections": [{"node": "3", "output": "input_1"}]}},
                            "pos_x": 320,
                            "pos_y": 120,
                        },
                        "3": {
                            "id": 3,
                            "name": "review",
                            "data": {"label": "Analyst review"},
                            "class": "review",
                            "html": "<div class='node-review'>Analyst review</div>",
                            "typenode": False,
                            "inputs": {"input_1": {"connections": [{"node": "2", "input": "output_1"}]}},
                            "outputs": {"output_1": {"connections": [{"node": "4", "output": "input_1"}]}},
                            "pos_x": 560,
                            "pos_y": 120,
                        },
                        "4": {
                            "id": 4,
                            "name": "rpa",
                            "data": {"label": "Desktop RPA → SAP"},
                            "class": "rpa",
                            "html": "<div class='node-rpa'>Desktop RPA → SAP</div>",
                            "typenode": False,
                            "inputs": {"input_1": {"connections": [{"node": "3", "input": "output_1"}]}},
                            "outputs": {},
                            "pos_x": 800,
                            "pos_y": 120,
                        },
                    }
                }
            }
        }
        workflows = [
            WorkflowDefinition(
                id="wf-invoice",
                workflow_type=WorkflowType.INVOICE_EXTRACTION,
                name="Invoice intake pipeline",
                description="Extract invoice fields from PDF, XML, and email attachments in the shared mailbox.",
                diagram=default_diagram,
                updated_at=_now(),
            ).model_dump(),
            WorkflowDefinition(
                id="wf-contract",
                workflow_type=WorkflowType.CONTRACT_EXTRACTION,
                name="REM contract booking",
                description="Parse lease contracts and prepare REM postings for SAP.",
                diagram=default_diagram,
                updated_at=_now(),
            ).model_dump(),
            WorkflowDefinition(
                id="wf-payment",
                workflow_type=WorkflowType.PAYMENT_BATCH,
                name="Payment batch upload",
                description="Aggregate approved payments and upload batch file to SAP.",
                diagram=default_diagram,
                updated_at=_now(),
            ).model_dump(),
            WorkflowDefinition(
                id="wf-inventory",
                workflow_type=WorkflowType.INVENTORY_EXTRACTION,
                name="Inventory registration",
                description="Capture procured assets and amortization schedule for SAP asset accounting.",
                diagram=default_diagram,
                updated_at=_now(),
            ).model_dump(),
        ]
        _write_json(WORKFLOWS_FILE, workflows)

    if not INVOICES_FILE.exists():
        invoices = [
            InvoiceRecord(
                id="inv-001",
                source_mailbox="ap-invoices@client.com",
                file_name="INV-2024-8841.pdf",
                format="PDF",
                vendor="Acme Facilities GmbH",
                invoice_number="INV-2024-8841",
                invoice_date="2024-11-15",
                amount=12450.00,
                currency="EUR",
                cost_center="CC-4100",
                gl_account="600100",
                status="pending_review",
                extracted_fields={
                    "tax_amount": 1987.50,
                    "payment_terms": "Net 30",
                    "po_reference": "PO-77821",
                },
            ).model_dump(),
            InvoiceRecord(
                id="inv-002",
                source_mailbox="ap-invoices@client.com",
                file_name="utility_nov_2024.xml",
                format="XML",
                vendor="Stadtwerke München",
                invoice_number="SW-991204",
                invoice_date="2024-11-28",
                amount=3420.18,
                currency="EUR",
                cost_center="CC-4200",
                gl_account="600210",
                status="pending_review",
                extracted_fields={"meter_id": "M-4421", "consumption_kwh": 18420},
            ).model_dump(),
        ]
        _write_json(INVOICES_FILE, invoices)

    if not CONTRACTS_FILE.exists():
        contracts = [
            ContractRecord(
                id="ctr-001",
                file_name="lease_munich_office.pdf",
                lessee="Client AG",
                lessor="PropInvest RE GmbH",
                start_date="2025-01-01",
                end_date="2029-12-31",
                monthly_payment=28500.00,
                currency="EUR",
                rem_type="Operating lease (IFRS 16)",
                status="pending_review",
                extracted_fields={"discount_rate": 3.2, "right_of_use_asset": 1250000},
            ).model_dump(),
        ]
        _write_json(CONTRACTS_FILE, contracts)

    if not PAYMENTS_FILE.exists():
        payments = [
            PaymentBatch(
                id="pay-001",
                batch_name="November vendor run",
                line_count=48,
                total_amount=892340.55,
                currency="EUR",
                status="ready_for_upload",
                created_at="2024-12-01",
            ).model_dump(),
        ]
        _write_json(PAYMENTS_FILE, payments)

    if not INVENTORY_FILE.exists():
        inventory = [
            InventoryRecord(
                id="ast-001",
                description="ERP server cluster — Phase 2",
                purchase_date="2024-10-15",
                cost=185000.00,
                currency="EUR",
                useful_life_months=60,
                amortization_method="Straight-line",
                status="pending_registration",
            ).model_dump(),
        ]
        _write_json(INVENTORY_FILE, inventory)

    if not RPA_LOG_FILE.exists():
        _write_json(RPA_LOG_FILE, [])


def list_workflows() -> list[dict]:
    return _read_json(WORKFLOWS_FILE, [])


def get_workflow(workflow_id: str) -> dict | None:
    for wf in list_workflows():
        if wf["id"] == workflow_id:
            return wf
    return None


def save_workflow(workflow: dict) -> dict:
    workflows = list_workflows()
    workflow["updated_at"] = _now()
    found = False
    for i, wf in enumerate(workflows):
        if wf["id"] == workflow["id"]:
            workflows[i] = workflow
            found = True
            break
    if not found:
        workflows.append(workflow)
    _write_json(WORKFLOWS_FILE, workflows)
    return workflow


def list_invoices() -> list[dict]:
    return _read_json(INVOICES_FILE, [])


def get_invoice(invoice_id: str) -> dict | None:
    return next((i for i in list_invoices() if i["id"] == invoice_id), None)


def update_invoice(invoice_id: str, updates: dict) -> dict | None:
    invoices = list_invoices()
    for i, inv in enumerate(invoices):
        if inv["id"] == invoice_id:
            inv.update(updates)
            invoices[i] = inv
            _write_json(INVOICES_FILE, invoices)
            return inv
    return None


def list_contracts() -> list[dict]:
    return _read_json(CONTRACTS_FILE, [])


def get_contract(contract_id: str) -> dict | None:
    return next((c for c in list_contracts() if c["id"] == contract_id), None)


def update_contract(contract_id: str, updates: dict) -> dict | None:
    contracts = list_contracts()
    for i, ctr in enumerate(contracts):
        if ctr["id"] == contract_id:
            ctr.update(updates)
            contracts[i] = ctr
            _write_json(CONTRACTS_FILE, contracts)
            return ctr
    return None


def list_payments() -> list[dict]:
    return _read_json(PAYMENTS_FILE, [])


def get_payment(payment_id: str) -> dict | None:
    return next((p for p in list_payments() if p["id"] == payment_id), None)


def update_payment(payment_id: str, updates: dict) -> dict | None:
    payments = list_payments()
    for i, pay in enumerate(payments):
        if pay["id"] == payment_id:
            pay.update(updates)
            payments[i] = pay
            _write_json(PAYMENTS_FILE, payments)
            return pay
    return None


def list_inventory() -> list[dict]:
    return _read_json(INVENTORY_FILE, [])


def get_inventory_item(item_id: str) -> dict | None:
    return next((a for a in list_inventory() if a["id"] == item_id), None)


def update_inventory(item_id: str, updates: dict) -> dict | None:
    items = list_inventory()
    for i, item in enumerate(items):
        if item["id"] == item_id:
            item.update(updates)
            items[i] = item
            _write_json(INVENTORY_FILE, items)
            return item
    return None


def create_inventory_item(data: dict) -> dict:
    item = {"id": f"ast-{uuid4().hex[:8]}", **data, "status": "pending_registration"}
    items = list_inventory()
    items.append(item)
    _write_json(INVENTORY_FILE, items)
    return item


def log_rpa_job(job: dict) -> dict:
    job["id"] = job.get("id") or f"rpa-{uuid4().hex[:8]}"
    job["created_at"] = _now()
    logs = _read_json(RPA_LOG_FILE, [])
    logs.insert(0, job)
    _write_json(RPA_LOG_FILE, logs[:100])
    return job


def list_rpa_jobs(limit: int = 20) -> list[dict]:
    return _read_json(RPA_LOG_FILE, [])[:limit]
