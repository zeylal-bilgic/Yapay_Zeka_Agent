"""Read-only training agent for fictional supplier invoice records.

Default mode is deterministic rules. Optional LLM mode uses function calling to
select among a small allow-list of read-only checks; it has no write tools.
"""
from __future__ import annotations

import csv
import json
import os
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
# Include every review candidate in the machine-readable report and workbook.
MAX_EXAMPLES = 10000


def load_dotenv() -> None:
    """Read simple KEY=VALUE lines from python/.env without printing secrets."""
    env_file = Path(__file__).with_name(".env")
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"\''))


def read_csv(name: str) -> list[dict[str, str]]:
    path = DATA / name
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def money(value: str | float | None) -> float:
    try:
        return round(float(value or 0), 2)
    except (TypeError, ValueError):
        return 0.0


def _result(control: str, title: str, interpretation: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "control": control,
        "title": title,
        "count": len(rows),
        "interpretation": interpretation,
        "examples": rows[:MAX_EXAMPLES],
        "examples_truncated": len(rows) > MAX_EXAMPLES,
    }


def check_duplicate_invoice_references() -> dict[str, Any]:
    """Find repeated supplier + invoice reference combinations."""
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in read_csv("invoices.csv"):
        groups[(row["vendor_id"], row["vendor_invoice_no"].strip().casefold())].append(row)
    flagged = []
    for (vendor, ref), rows in groups.items():
        if ref and len(rows) > 1:
            flagged.append({
                "vendor_id": vendor, "vendor_invoice_no": rows[0]["vendor_invoice_no"],
                "invoice_ids": [r["invoice_id"] for r in rows], "record_count": len(rows),
                "sum_gross_amount": round(sum(money(r["gross_amount"]) for r in rows), 2),
            })
    return _result("duplicate_reference", "Yinelenen tedarikçi fatura referansı", "Aynı referansın tekrar etmesi inceleme sinyalidir; düzeltme/iptal veya meşru tekrar olabilir.", flagged)


def check_purchase_order_variance() -> dict[str, Any]:
    """Compare invoice gross amounts with their linked purchase order amount."""
    orders = {r["po_id"]: r for r in read_csv("purchase_orders.csv")}
    flagged = []
    for inv in read_csv("invoices.csv"):
        po = orders.get(inv["po_id"])
        if not po:
            continue
        invoice_amount = money(inv["gross_amount"])
        po_amount = money(po["expected_gross_amount"])
        diff = round(invoice_amount - po_amount, 2)
        pct = abs(diff) / po_amount if po_amount else 0
        if abs(diff) > 100 and pct > 0.10:
            flagged.append({"invoice_id": inv["invoice_id"], "vendor_id": inv["vendor_id"], "po_id": inv["po_id"],
                            "invoice_amount": invoice_amount, "po_expected_amount": po_amount,
                            "difference": diff, "difference_percent": round(pct * 100, 2)})
    flagged.sort(key=lambda x: abs(x["difference_percent"]), reverse=True)
    return _result("po_variance", "Fatura ile sipariş tutarı farkı", "Tutar farkı fiyat, miktar, vergi, kur, kısmi teslimat veya veri hatasıyla açıklanabilir; kaynak belge karşılaştırılmalıdır.", flagged)


def check_approval_limit() -> dict[str, Any]:
    """Find invoices whose amount exceeds the synthetic approval_limit field."""
    flagged = []
    for inv in read_csv("invoices.csv"):
        amount, limit = money(inv["gross_amount"]), money(inv["approval_limit"])
        if amount > limit:
            flagged.append({"invoice_id": inv["invoice_id"], "vendor_id": inv["vendor_id"],
                            "gross_amount": amount, "approval_limit": limit,
                            "limit_excess": round(amount - limit, 2), "approved_by": inv["approved_by"] or None})
    flagged.sort(key=lambda x: x["limit_excess"], reverse=True)
    return _result("approval_limit", "Temsili onay limiti aşımı", "Bu örnek limit, gerçek şirket yetki matrisi değildir. Yetki, ek onay ve istisna kayıtları doğrulanmalıdır.", flagged)


def check_payment_without_approval() -> dict[str, Any]:
    """Find a payment recorded while the approval identity is blank."""
    flagged = []
    for inv in read_csv("invoices.csv"):
        paid = money(inv["paid_amount"])
        if paid > 0 and not inv["approved_by"].strip():
            flagged.append({"invoice_id": inv["invoice_id"], "vendor_id": inv["vendor_id"],
                            "gross_amount": money(inv["gross_amount"]), "paid_amount": paid,
                            "payment_date": inv["payment_date"], "payment_reference": inv["payment_reference"]})
    flagged.sort(key=lambda x: x["paid_amount"], reverse=True)
    return _result("paid_without_approval", "Onay alanı boşken ödeme kaydı", "Alan boşluğu otomatik olarak onayın hiç alınmadığını kanıtlamaz; farklı onay kanalı, aktarım veya kayıt eşlemesi incelenmelidir.", flagged)


def check_same_day_vendor_clusters() -> dict[str, Any]:
    """Find same-vendor/date groups whose sum exceeds their largest recorded limit."""
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for inv in read_csv("invoices.csv"):
        groups[(inv["vendor_id"], inv["invoice_date"])].append(inv)
    flagged = []
    for (vendor, day), rows in groups.items():
        if len(rows) < 2:
            continue
        # If the same supplier invoice reference repeats, that group belongs to
        # the duplicate-reference control and should not be double-labelled as splitting.
        refs = [r["vendor_invoice_no"].strip().casefold() for r in rows]
        if len(set(refs)) < len(refs):
            continue
        total = sum(money(r["gross_amount"]) for r in rows)
        max_limit = max(money(r["approval_limit"]) for r in rows)
        each_under = all(money(r["gross_amount"]) <= money(r["approval_limit"]) for r in rows)
        if total > max_limit and each_under:
            flagged.append({"vendor_id": vendor, "invoice_date": day, "invoice_ids": [r["invoice_id"] for r in rows],
                            "invoice_count": len(rows), "daily_total": round(total, 2), "largest_single_limit": max_limit})
    flagged.sort(key=lambda x: x["daily_total"], reverse=True)
    return _result("same_day_cluster", "Aynı gün tedarikçi fatura grubu", "Toplamın limit üstünde olması bölme yapıldığını göstermez; ayrı teslimatlar, siparişler ve onay akışıyla doğrulayın.", flagged)


CHECKS: dict[str, Callable[[], dict[str, Any]]] = {
    "check_duplicate_invoice_references": check_duplicate_invoice_references,
    "check_purchase_order_variance": check_purchase_order_variance,
    "check_approval_limit": check_approval_limit,
    "check_payment_without_approval": check_payment_without_approval,
    "check_same_day_vendor_clusters": check_same_day_vendor_clusters,
}


def openai_compatible_tools() -> list[dict[str, Any]]:
    descriptions = {
        "check_duplicate_invoice_references": "Aynı tedarikçi ve fatura numarasını tekrar eden sentetik faturaları bulur.",
        "check_purchase_order_variance": "Fatura brüt tutarını bağlı sipariş beklenen tutarıyla karşılaştırır.",
        "check_approval_limit": "Fatura tutarının kayıttaki temsili onay limitini aşıp aşmadığını bulur.",
        "check_payment_without_approval": "Ödeme tutarı varken onaylayan alanı boş kayıtları listeler.",
        "check_same_day_vendor_clusters": "Aynı tedarikçi ve tarihteki, tekil limit altında ama grup toplamı limit üstündeki kayıtları inceleme sinyali olarak bulur.",
    }
    return [{"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    }} for name, desc in descriptions.items()]


def call_model(messages: list[dict[str, Any]]) -> dict[str, Any]:
    base = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("LLM_MODEL", "").strip()
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not model or not key:
        raise RuntimeError("LLM_MODE=llm için LLM_MODEL ve LLM_API_KEY gerekir. Anahtarı sohbete göndermeyin.")
    payload = {"model": model, "messages": messages, "tools": openai_compatible_tools(), "tool_choice": "auto", "temperature": 0.1}
    request = urllib.request.Request(
        f"{base}/chat/completions", data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:1200]
        raise RuntimeError(f"Model API yanıtı {exc.code}: {body}") from exc


def run_llm_agent() -> tuple[list[dict[str, Any]], str, list[str]]:
    system = (
        "Sen sentetik tedarikçi faturaları için denetim destek asistanısın. Sana yalnızca araç çıktıları verilir. "
        "Bir görevi alt kontrol adımlarına planla; gereken izinli salt-okunur araçları çağır. En fazla 5 tur. "
        "Kişiyi suçlama, hile olduğunu kesin söyleme, yaptırım veya ödeme kararı verme. Her bulguyu kanıt ve sınırlamasıyla açıkla. "
        "Araçlar sentetik veridir. Kişisel veya gerçek SAP verisi yoktur. Araç dışı işlem yapma."
    )
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": "Sentetik örnek dönemde fatura kontrollerini incele. Kontrol sırasını sen belirle, bulguları insan denetçinin doğrulayacağı şekilde özetle."},
    ]
    findings: list[dict[str, Any]] = []
    calls_log: list[str] = []
    final_text = ""
    for _round in range(5):
        response = call_model(messages)
        message = response["choices"][0]["message"]
        messages.append(message)
        calls = message.get("tool_calls") or []
        if not calls:
            final_text = message.get("content") or "Model yanıt metni üretmedi. Aşağıdaki araç çıktıları kullanılabilir."
            break
        for call in calls:
            name = call.get("function", {}).get("name", "")
            call_id = call.get("id", "")
            if name not in CHECKS:
                tool_out = {"error": "Bu kontrol izin listesinde bulunmuyor."}
            else:
                tool_out = CHECKS[name]()
                findings.append(tool_out)
                calls_log.append(name)
            messages.append({"role": "tool", "tool_call_id": call_id, "content": json.dumps(tool_out, ensure_ascii=False)})
    else:
        final_text = "Ajanın güvenli araç turu sınırına ulaşıldı; mevcut bulgular aşağıda listelenmiştir."
    # Ensure all five baseline controls exist in the audit pack even if model doesn't choose them.
    control_ids = {
        "check_duplicate_invoice_references": "duplicate_reference",
        "check_purchase_order_variance": "po_variance",
        "check_approval_limit": "approval_limit",
        "check_payment_without_approval": "paid_without_approval",
        "check_same_day_vendor_clusters": "same_day_cluster",
    }
    existing = {item["control"] for item in findings}
    for name, fn in CHECKS.items():
        if control_ids[name] not in existing:
            findings.append(fn())
    return findings, final_text, calls_log


def run_rules_agent() -> tuple[list[dict[str, Any]], str, list[str]]:
    findings = [check() for check in CHECKS.values()]
    return findings, "Kural modu: tüm izinli kontroller sabit ve tekrarlanabilir sırayla çalıştırıldı. LLM çağrısı yapılmadı.", list(CHECKS)


def render_report(mode: str, findings: list[dict[str, Any]], narrative: str, calls: list[str]) -> str:
    now = date.today().isoformat()
    lines = ["# Denetim destek raporu", "", f"- Rapor tarihi: {now}", f"- Çalışma modu: {mode}", "- Veri: sentetik eğitim kayıtları", "",
             "> Bu rapor inceleme sinyalleri sunar. Bulgular suç, hata veya uygunsuzluk kararı değildir; her kayıt kaynak belge ve süreç sahibiyle doğrulanmalıdır.", "",
             "## Ajanın planı", "", narrative, "", "## Kontrol bulguları", ""]
    for f in findings:
        lines.extend([f"### {f['title']} — {f['count']} aday", "", f["interpretation"], ""])
        for ex in f["examples"][:5]:
            lines.append(f"- `{json.dumps(ex, ensure_ascii=False)}`")
        if not f["examples"]:
            lines.append("- Bu kontrol için aday bulunmadı.")
        lines.append("")
    lines.extend(["## Araç çağrıları", "", ", ".join(calls) if calls else "Araç çağrısı yok.", "",
                  "## İnceleme adımları", "", "1. Her adayın orijinal fatura, sipariş, onay ve ödeme kaydını bulun.",
                  "2. İptal/düzeltme belgeleri, iade, kısmi teslimat, vergi ve kur farkı gibi makul açıklamaları araştırın.",
                  "3. İşlem sahibinden/bağımsız süreç sahibinden doğrulama alın; görevler ayrılığına dikkat edin.",
                  "4. Yalnızca doğrulanmış kanıtı insan denetçi değerlendirsin ve kayıt altına alsın.", ""])
    return "\n".join(lines)


def main() -> None:
    load_dotenv()
    mode = os.environ.get("LLM_MODE", "rules").strip().lower()
    if mode == "llm":
        findings, narrative, calls = run_llm_agent()
    else:
        mode = "rules"
        findings, narrative, calls = run_rules_agent()
    REPORTS.mkdir(parents=True, exist_ok=True)
    report = {"mode": mode, "dataset": "synthetic", "checks": findings, "agent_plan_and_summary": narrative, "tool_calls": calls}
    (REPORTS / "audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPORTS / "audit_report.md").write_text(render_report(mode, findings, narrative, calls), encoding="utf-8")
    print(f"Mod: {mode} | Fatura satırı: {len(read_csv('invoices.csv'))}")
    for result in findings:
        print(f"- {result['title']}: {result['count']} inceleme adayı")
    print(f"Raporlar kaydedildi: {REPORTS}")
    print("Hatırlatma: Adaylar kesin hata/usulsüzlük veya kişi hakkında hüküm değildir.")


if __name__ == "__main__":
    main()
