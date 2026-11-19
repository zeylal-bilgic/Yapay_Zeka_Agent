# Denetim destek raporu

- Çalışma modu: rules
- Veri: sentetik eğitim kayıtları

> Bu rapor inceleme sinyalleri sunar. Bulgular suç, hata veya uygunsuzluk kararı değildir; her kayıt kaynak belge ve süreç sahibiyle doğrulanmalıdır.

## Ajanın planı

Kural modu: tüm izinli kontroller sabit ve tekrarlanabilir sırayla çalıştırıldı. LLM çağrısı yapılmadı.

## Kontrol bulguları

### Yinelenen tedarikçi fatura referansı — 12 aday

Aynı referansın tekrar etmesi inceleme sinyalidir; düzeltme/iptal veya meşru tekrar olabilir.

- `{"vendor_id": "V0178", "vendor_invoice_no": "DUP-V0178-00640", "invoice_ids": ["INV000641", "INV005641"], "record_count": 2, "sum_gross_amount": 25054.6}`
- `{"vendor_id": "V0137", "vendor_invoice_no": "DUP-V0137-02114", "invoice_ids": ["INV002115", "INV007115"], "record_count": 2, "sum_gross_amount": 14641.86}`
- `{"vendor_id": "V0060", "vendor_invoice_no": "DUP-V0060-02121", "invoice_ids": ["INV002122", "INV007122"], "record_count": 2, "sum_gross_amount": 2182.34}`
- `{"vendor_id": "V0019", "vendor_invoice_no": "DUP-V0019-02847", "invoice_ids": ["INV002848", "INV007848"], "record_count": 2, "sum_gross_amount": 21616.44}`
- `{"vendor_id": "V0162", "vendor_invoice_no": "DUP-V0162-03378", "invoice_ids": ["INV003379", "INV008379"], "record_count": 2, "sum_gross_amount": 32722.44}`

### Fatura ile sipariş tutarı farkı — 28 aday

Tutar farkı fiyat, miktar, vergi, kur, kısmi teslimat veya veri hatasıyla açıklanabilir; kaynak belge karşılaştırılmalıdır.

- `{"invoice_id": "INV003899", "vendor_id": "V0085", "po_id": "PO003899", "invoice_amount": 29500.0, "po_expected_amount": 277.48, "difference": 29222.52, "difference_percent": 10531.4}`
- `{"invoice_id": "INV004247", "vendor_id": "V0081", "po_id": "PO004247", "invoice_amount": 118000.0, "po_expected_amount": 1887.27, "difference": 116112.73, "difference_percent": 6152.42}`
- `{"invoice_id": "INV004364", "vendor_id": "V0131", "po_id": "PO004364", "invoice_amount": 59000.0, "po_expected_amount": 1147.15, "difference": 57852.85, "difference_percent": 5043.18}`
- `{"invoice_id": "INV001920", "vendor_id": "V0110", "po_id": "PO001920", "invoice_amount": 118000.0, "po_expected_amount": 2549.18, "difference": 115450.82, "difference_percent": 4528.94}`
- `{"invoice_id": "INV004451", "vendor_id": "V0170", "po_id": "PO004451", "invoice_amount": 59000.0, "po_expected_amount": 1459.14, "difference": 57540.86, "difference_percent": 3943.48}`

### Temsili onay limiti aşımı — 12 aday

Bu örnek limit, gerçek şirket yetki matrisi değildir. Yetki, ek onay ve istisna kayıtları doğrulanmalıdır.

- `{"invoice_id": "INV001920", "vendor_id": "V0110", "gross_amount": 118000.0, "approval_limit": 100000.0, "limit_excess": 18000.0, "approved_by": "USR024"}`
- `{"invoice_id": "INV004247", "vendor_id": "V0081", "gross_amount": 118000.0, "approval_limit": 100000.0, "limit_excess": 18000.0, "approved_by": null}`
- `{"invoice_id": "INV004510", "vendor_id": "V0146", "gross_amount": 118000.0, "approval_limit": 100000.0, "limit_excess": 18000.0, "approved_by": "USR015"}`
- `{"invoice_id": "INV001842", "vendor_id": "V0032", "gross_amount": 59000.0, "approval_limit": 50000.0, "limit_excess": 9000.0, "approved_by": "USR012"}`
- `{"invoice_id": "INV002423", "vendor_id": "V0126", "gross_amount": 59000.0, "approval_limit": 50000.0, "limit_excess": 9000.0, "approved_by": "USR020"}`

### Onay alanı boşken ödeme kaydı — 10 aday

Alan boşluğu otomatik olarak onayın hiç alınmadığını kanıtlamaz; farklı onay kanalı, aktarım veya kayıt eşlemesi incelenmelidir.

- `{"invoice_id": "INV000952", "vendor_id": "V0143", "gross_amount": 9856.52, "paid_amount": 9856.52, "payment_date": "2025-10-06", "payment_reference": "PAY-NOAPP-00951"}`
- `{"invoice_id": "INV000275", "vendor_id": "V0147", "gross_amount": 8599.59, "paid_amount": 8599.59, "payment_date": "2026-03-06", "payment_reference": "PAY-NOAPP-00274"}`
- `{"invoice_id": "INV000256", "vendor_id": "V0106", "gross_amount": 8550.04, "paid_amount": 8550.04, "payment_date": "2026-05-09", "payment_reference": "PAY-NOAPP-00255"}`
- `{"invoice_id": "INV003714", "vendor_id": "V0083", "gross_amount": 5737.22, "paid_amount": 5737.22, "payment_date": "2025-07-15", "payment_reference": "PAY-NOAPP-03713"}`
- `{"invoice_id": "INV001903", "vendor_id": "V0094", "gross_amount": 3173.44, "paid_amount": 3173.44, "payment_date": "2025-10-03", "payment_reference": "PAY-NOAPP-01902"}`

### Aynı gün tedarikçi fatura grubu — 8 aday

Toplamın limit üstünde olması bölme yapıldığını göstermez; ayrı teslimatlar, siparişler ve onay akışıyla doğrulayın.

- `{"vendor_id": "VSPLIT007", "invoice_date": "2026-02-13", "invoice_ids": ["INV000032", "INV004737"], "invoice_count": 2, "daily_total": 32000.0, "largest_single_limit": 25000.0}`
- `{"vendor_id": "VSPLIT003", "invoice_date": "2026-02-05", "invoice_ids": ["INV001001", "INV001997"], "invoice_count": 2, "daily_total": 32000.0, "largest_single_limit": 25000.0}`
- `{"vendor_id": "VSPLIT004", "invoice_date": "2026-02-07", "invoice_ids": ["INV001208", "INV001362"], "invoice_count": 2, "daily_total": 32000.0, "largest_single_limit": 25000.0}`
- `{"vendor_id": "VSPLIT001", "invoice_date": "2026-02-01", "invoice_ids": ["INV001223", "INV004518"], "invoice_count": 2, "daily_total": 32000.0, "largest_single_limit": 25000.0}`
- `{"vendor_id": "VSPLIT008", "invoice_date": "2026-02-15", "invoice_ids": ["INV001727", "INV004544"], "invoice_count": 2, "daily_total": 32000.0, "largest_single_limit": 25000.0}`

## Araç çağrıları

check_duplicate_invoice_references, check_purchase_order_variance, check_approval_limit, check_payment_without_approval, check_same_day_vendor_clusters

## İnceleme adımları

1. Her adayın orijinal fatura, sipariş, onay ve ödeme kaydını bulun.
2. İptal/düzeltme belgeleri, iade, kısmi teslimat, vergi ve kur farkı gibi makul açıklamaları araştırın.
3. İşlem sahibinden/bağımsız süreç sahibinden doğrulama alın; görevler ayrılığına dikkat edin.
4. Yalnızca doğrulanmış kanıtı insan denetçi değerlendirsin ve kayıt altına alsın.
