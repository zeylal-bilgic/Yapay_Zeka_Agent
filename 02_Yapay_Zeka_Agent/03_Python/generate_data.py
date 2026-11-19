"""Create deterministic, fictional SAP-like finance records for learning."""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RNG = random.Random(20261105)
VENDORS = [f"V{n:04d}" for n in range(1, 181)]
LIMITS = [10000, 25000, 50000, 100000]
INVOICE_FIELDS = [
    "invoice_id", "vendor_id", "vendor_invoice_no", "po_id", "invoice_date",
    "due_date", "gross_amount", "currency", "approved_by", "approval_limit",
    "approved_at", "paid_amount", "payment_date", "payment_reference", "document_status",
]
PO_FIELDS = ["po_id", "vendor_id", "po_date", "expected_gross_amount", "currency"]


def iso(d: date | None) -> str:
    return d.isoformat() if d else ""


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    start = date(2025, 1, 1)
    invoices: list[dict[str, str]] = []
    orders: dict[str, dict[str, str]] = {}
    truth: list[dict[str, str]] = []

    for i in range(1, 5001):
        invoice_date = start + timedelta(days=RNG.randrange(600))
        vendor = RNG.choice(VENDORS)
        approval_limit = RNG.choice(LIMITS)
        # Most baseline invoices are comfortably below authority limits.
        amount = round(RNG.uniform(250, min(approval_limit * 0.20, 20000)), 2)
        po_id = f"PO{i:06d}"
        expected = round(amount * RNG.uniform(0.985, 1.015), 2)
        orders[po_id] = {
            "po_id": po_id, "vendor_id": vendor, "po_date": iso(invoice_date - timedelta(days=RNG.randrange(0, 9))),
            "expected_gross_amount": f"{expected:.2f}", "currency": "TRY",
        }
        paid = RNG.random() > 0.20
        approved = (RNG.random() > 0.025) or paid
        approved_date = invoice_date + timedelta(days=RNG.randrange(0, 5)) if approved else None
        pay_date = invoice_date + timedelta(days=RNG.randrange(1, 30)) if paid else None
        paid_amount = amount if paid else 0.0
        invoices.append({
            "invoice_id": f"INV{i:06d}", "vendor_id": vendor, "vendor_invoice_no": f"F-{vendor}-{i:06d}",
            "po_id": po_id, "invoice_date": iso(invoice_date), "due_date": iso(invoice_date + timedelta(days=30)),
            "gross_amount": f"{amount:.2f}", "currency": "TRY", "approved_by": f"USR{RNG.randrange(1, 31):03d}" if approved else "",
            "approval_limit": f"{approval_limit:.2f}", "approved_at": iso(approved_date), "paid_amount": f"{paid_amount:.2f}",
            "payment_date": iso(pay_date), "payment_reference": f"PAY{i:06d}" if paid else "",
            "document_status": "PAID" if paid else ("APPROVED" if approved else "PENDING"),
        })

    # Pick disjoint records so each training case has a clear planted cause.
    available = list(range(len(invoices)))
    RNG.shuffle(available)

    def take(n: int) -> list[int]:
        picked = available[:n]
        del available[:n]
        return picked

    # Duplicate vendor invoice references on distinct records.
    for idx in take(12):
        base = invoices[idx]
        base["vendor_invoice_no"] = f"DUP-{base['vendor_id']}-{idx:05d}"
        duplicate = dict(base)
        duplicate["invoice_id"] = f"INV{5001 + idx:06d}"
        duplicate["po_id"] = ""
        duplicate["payment_reference"] = f"PAY-DUP-{idx:05d}"
        invoices.append(duplicate)
        truth.append({"invoice_id": base["invoice_id"], "scenario": "duplicate_invoice", "note": "Aynı tedarikçi/fatura referansı ikinci kayıtta tekrarlandı."})
        truth.append({"invoice_id": duplicate["invoice_id"], "scenario": "duplicate_invoice", "note": "Aynı tedarikçi/fatura referansı ilk kayıtta tekrarlandı."})

    # Amount mismatch: alter invoice amount, preserve the order record.
    for idx in take(16):
        inv = invoices[idx]
        expected = float(orders[inv["po_id"]]["expected_gross_amount"])
        inv["gross_amount"] = f"{expected * 1.24:.2f}"
        inv["paid_amount"] = inv["gross_amount"] if inv["payment_date"] else "0.00"
        truth.append({"invoice_id": inv["invoice_id"], "scenario": "po_amount_variance", "note": "Sipariş tutarından kasıtlı olarak belirgin farklılaştırıldı."})

    # Approval limit breaches: the record says it was approved, but amount > recorded limit.
    for idx in take(12):
        inv = invoices[idx]
        limit = float(inv["approval_limit"])
        inv["gross_amount"] = f"{limit * 1.18:.2f}"
        inv["paid_amount"] = inv["gross_amount"] if inv["payment_date"] else "0.00"
        truth.append({"invoice_id": inv["invoice_id"], "scenario": "approval_limit_breach", "note": "Örnek senaryoda tutar, kayıttaki temsili onay limitini aşıyor."})

    # Paid without approval record.
    for idx in take(10):
        inv = invoices[idx]
        inv["approved_by"] = ""
        inv["approved_at"] = ""
        inv["paid_amount"] = inv["gross_amount"]
        inv["payment_date"] = iso(date.fromisoformat(inv["invoice_date"]) + timedelta(days=4))
        inv["payment_reference"] = f"PAY-NOAPP-{idx:05d}"
        inv["document_status"] = "PAID"
        truth.append({"invoice_id": inv["invoice_id"], "scenario": "paid_without_approval", "note": "Sentetik kayıtta ödeme var, onay alanı boş bırakıldı."})

    # Invoice splitting candidate: two invoices, same vendor and date, each under limit.
    split_ids = take(16)
    for pair_no in range(0, len(split_ids), 2):
        idx1, idx2 = split_ids[pair_no:pair_no + 2]
        inv1, inv2 = invoices[idx1], invoices[idx2]
        vendor = f"VSPLIT{pair_no // 2 + 1:03d}"
        same_day = date(2026, 2, 1) + timedelta(days=pair_no)
        limit = 25000.0
        for k, inv in enumerate((inv1, inv2), start=1):
            inv["vendor_id"] = vendor
            inv["vendor_invoice_no"] = f"SPLIT-{vendor}-{k}"
            inv["invoice_date"] = iso(same_day)
            inv["due_date"] = iso(same_day + timedelta(days=30))
            inv["approval_limit"] = f"{limit:.2f}"
            inv["gross_amount"] = "16000.00"
            inv["paid_amount"] = "0.00"
            inv["approved_by"] = "USR005"
            inv["approved_at"] = iso(same_day)
            inv["payment_date"] = ""
            inv["payment_reference"] = ""
            inv["document_status"] = "APPROVED"
            # PO IDs remain distinct and associated to the new synthetic vendor.
            if inv["po_id"]:
                orders[inv["po_id"]]["vendor_id"] = vendor
                orders[inv["po_id"]]["expected_gross_amount"] = "16000.00"
        for inv in (inv1, inv2):
            truth.append({"invoice_id": inv["invoice_id"], "scenario": "same_day_threshold_cluster", "note": "İki ayrı faturanın günlük toplamı temsili onay limitini aşıyor; tek başına bölme kanıtı değildir."})

    with (DATA / "invoices.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=INVOICE_FIELDS)
        writer.writeheader(); writer.writerows(invoices)
    with (DATA / "purchase_orders.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=PO_FIELDS)
        writer.writeheader(); writer.writerows(orders.values())
    with (DATA / "scenario_truth.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["invoice_id", "scenario", "note"])
        writer.writeheader(); writer.writerows(truth)
    print(f"Faturalar: {len(invoices)} | Siparişler: {len(orders)} | Senaryo etiketleri: {len(truth)}")
    print(f"Dosyalar: {DATA}")


if __name__ == "__main__":
    main()
