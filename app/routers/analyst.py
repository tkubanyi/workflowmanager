from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.auth import require_user
from app.templating import template_response
from app.models import Role
from app.storage import (
    get_contract,
    get_inventory_item,
    get_invoice,
    get_payment,
    list_contracts,
    list_inventory,
    list_invoices,
    list_payments,
    list_rpa_jobs,
    log_rpa_job,
    update_contract,
    update_inventory,
    update_invoice,
    update_payment,
)

router = APIRouter(tags=["analyst-pages"])


def _require_analyst(request: Request):
    return require_user(request, roles=[Role.ANALYST, Role.ADMIN])


@router.get("/analyst/invoices")
def analyst_invoices(request: Request):
    user = _require_analyst(request)
    return template_response(
        request,
        "analyst/invoices.html",
        {"user": user, "invoices": list_invoices()},
    )


@router.get("/analyst/invoices/{invoice_id}")
def analyst_invoice_detail(request: Request, invoice_id: str):
    user = _require_analyst(request)
    invoice = get_invoice(invoice_id)
    if not invoice:
        return RedirectResponse("/analyst/invoices", status_code=303)
    return template_response(
        request,
        "analyst/invoice_detail.html",
        {"user": user, "invoice": invoice, "rpa_jobs": list_rpa_jobs(5)},
    )


@router.post("/analyst/invoices/{invoice_id}/approve-rpa")
def approve_invoice_rpa(
    request: Request,
    invoice_id: str,
    vendor: str = Form(...),
    invoice_number: str = Form(...),
    amount: float = Form(...),
    gl_account: str = Form(...),
    cost_center: str = Form(...),
):
    _require_analyst(request)
    invoice = get_invoice(invoice_id)
    if not invoice:
        return RedirectResponse("/analyst/invoices", status_code=303)

    update_invoice(
        invoice_id,
        {
            "vendor": vendor,
            "invoice_number": invoice_number,
            "amount": amount,
            "gl_account": gl_account,
            "cost_center": cost_center,
            "status": "rpa_queued",
        },
    )
    log_rpa_job(
        {
            "type": "sap_invoice_entry",
            "entity_id": invoice_id,
            "status": "queued",
            "message": "RPA bot will post invoice on analyst desktop SAP session",
            "payload": {
                "vendor": vendor,
                "invoice_number": invoice_number,
                "amount": amount,
                "gl_account": gl_account,
                "cost_center": cost_center,
            },
        }
    )
    return RedirectResponse(f"/analyst/invoices/{invoice_id}?rpa=queued", status_code=303)


@router.get("/analyst/contracts")
def analyst_contracts(request: Request):
    user = _require_analyst(request)
    return template_response(
        request,
        "analyst/contracts.html",
        {"user": user, "contracts": list_contracts()},
    )


@router.get("/analyst/contracts/{contract_id}")
def analyst_contract_detail(request: Request, contract_id: str):
    user = _require_analyst(request)
    contract = get_contract(contract_id)
    if not contract:
        return RedirectResponse("/analyst/contracts", status_code=303)
    return template_response(
        request,
        "analyst/contract_detail.html",
        {"user": user, "contract": contract},
    )


@router.post("/analyst/contracts/{contract_id}/approve-rpa")
def approve_contract_rpa(
    request: Request,
    contract_id: str,
    lessee: str = Form(...),
    lessor: str = Form(...),
    monthly_payment: float = Form(...),
    rem_type: str = Form(...),
):
    _require_analyst(request)
    update_contract(
        contract_id,
        {
            "lessee": lessee,
            "lessor": lessor,
            "monthly_payment": monthly_payment,
            "rem_type": rem_type,
            "status": "rpa_queued",
        },
    )
    log_rpa_job(
        {
            "type": "sap_rem_contract",
            "entity_id": contract_id,
            "status": "queued",
            "message": "RPA will book REM contract in SAP on analyst workstation",
            "payload": {
                "lessee": lessee,
                "lessor": lessor,
                "monthly_payment": monthly_payment,
                "rem_type": rem_type,
            },
        }
    )
    return RedirectResponse(f"/analyst/contracts/{contract_id}?rpa=queued", status_code=303)


@router.get("/analyst/payments")
def analyst_payments(request: Request):
    user = _require_analyst(request)
    return template_response(
        request,
        "analyst/payments.html",
        {"user": user, "payments": list_payments()},
    )


@router.get("/analyst/payments/{payment_id}")
def analyst_payment_detail(request: Request, payment_id: str):
    user = _require_analyst(request)
    payment = get_payment(payment_id)
    if not payment:
        return RedirectResponse("/analyst/payments", status_code=303)
    return template_response(
        request,
        "analyst/payment_detail.html",
        {"user": user, "payment": payment},
    )


@router.post("/analyst/payments/{payment_id}/upload-sap")
def upload_payment_sap(request: Request, payment_id: str):
    _require_analyst(request)
    update_payment(
        payment_id,
        {"status": "uploaded_to_sap", "sap_upload_id": f"SAP-BATCH-{payment_id[-6:].upper()}"},
    )
    log_rpa_job(
        {
            "type": "sap_payment_batch",
            "entity_id": payment_id,
            "status": "completed",
            "message": "Payment batch file uploaded to SAP via RPA",
            "payload": {"payment_id": payment_id},
        }
    )
    return RedirectResponse(f"/analyst/payments/{payment_id}?uploaded=1", status_code=303)


@router.get("/analyst/inventory")
def analyst_inventory(request: Request):
    user = _require_analyst(request)
    return template_response(
        request,
        "analyst/inventory.html",
        {"user": user, "items": list_inventory()},
    )


@router.get("/analyst/inventory/new")
def analyst_inventory_new(request: Request):
    user = _require_analyst(request)
    return template_response(request, "analyst/inventory_new.html", {"user": user})


@router.post("/analyst/inventory/new")
def analyst_inventory_create(
    request: Request,
    description: str = Form(...),
    purchase_date: str = Form(...),
    cost: float = Form(...),
    currency: str = Form("EUR"),
    useful_life_months: int = Form(...),
    amortization_method: str = Form("Straight-line"),
):
    _require_analyst(request)
    from app.storage import create_inventory_item

    item = create_inventory_item(
        {
            "description": description,
            "purchase_date": purchase_date,
            "cost": cost,
            "currency": currency,
            "useful_life_months": useful_life_months,
            "amortization_method": amortization_method,
        }
    )
    return RedirectResponse(f"/analyst/inventory/{item['id']}", status_code=303)


@router.get("/analyst/inventory/{item_id}")
def analyst_inventory_detail(request: Request, item_id: str):
    user = _require_analyst(request)
    item = get_inventory_item(item_id)
    if not item:
        return RedirectResponse("/analyst/inventory", status_code=303)
    monthly = item["cost"] / item["useful_life_months"] if item["useful_life_months"] else 0
    return template_response(
        request,
        "analyst/inventory_detail.html",
        {"user": user, "item": item, "monthly_amortization": round(monthly, 2)},
    )


@router.post("/analyst/inventory/{item_id}/register-sap")
def register_inventory_sap(
    request: Request,
    item_id: str,
    useful_life_months: int = Form(...),
    amortization_method: str = Form(...),
):
    _require_analyst(request)
    update_inventory(
        item_id,
        {
            "useful_life_months": useful_life_months,
            "amortization_method": amortization_method,
            "status": "registered_in_sap",
            "sap_asset_id": f"ASSET-{item_id[-6:].upper()}",
        },
    )
    log_rpa_job(
        {
            "type": "sap_asset_registration",
            "entity_id": item_id,
            "status": "queued",
            "message": "RPA will create asset master and depreciation plan in SAP",
            "payload": {
                "useful_life_months": useful_life_months,
                "amortization_method": amortization_method,
            },
        }
    )
    return RedirectResponse(f"/analyst/inventory/{item_id}?registered=1", status_code=303)
