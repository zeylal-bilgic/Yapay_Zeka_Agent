USE sap_audit_lab;

-- 1) Yinelenme adayı: bu bir uyarıdır; iptal/düzeltme kayıtları ayrıca incelenmelidir.
SELECT vendor_id, vendor_invoice_no, COUNT(*) AS kayit_sayisi,
       GROUP_CONCAT(invoice_id ORDER BY invoice_id) AS invoice_ids,
       SUM(gross_amount) AS toplam_tutar
FROM invoices
GROUP BY vendor_id, vendor_invoice_no
HAVING COUNT(*) > 1
ORDER BY kayit_sayisi DESC, toplam_tutar DESC;

-- 2) Sipariş-fatura farkı. Mutlak fark ve yüzde fark gösterilir.
SELECT i.invoice_id, i.vendor_id, i.po_id, i.gross_amount,
       p.expected_gross_amount,
       ROUND(i.gross_amount - p.expected_gross_amount, 2) AS tutar_farki,
       ROUND(100 * ABS(i.gross_amount - p.expected_gross_amount)
             / NULLIF(p.expected_gross_amount, 0), 2) AS fark_yuzdesi
FROM invoices i
JOIN purchase_orders p ON p.po_id = i.po_id
WHERE ABS(i.gross_amount - p.expected_gross_amount) > 100
  AND ABS(i.gross_amount - p.expected_gross_amount)
      / NULLIF(p.expected_gross_amount, 0) > 0.10
ORDER BY fark_yuzdesi DESC;

-- 3) Onay limiti aşımı. Şirketin resmi yetki matrisi olmadan yorumlanmamalıdır.
SELECT invoice_id, vendor_id, gross_amount, approval_limit,
       approved_by, approved_at,
       gross_amount - approval_limit AS limit_asim_tutari
FROM invoices
WHERE gross_amount > approval_limit
ORDER BY limit_asim_tutari DESC;

-- 4) Onay alanı boşken ödeme kaydı bulunan faturalar.
SELECT invoice_id, vendor_id, gross_amount, paid_amount,
       payment_date, payment_reference, approved_by
FROM invoices
WHERE paid_amount > 0 AND NULLIF(TRIM(approved_by), '') IS NULL
ORDER BY paid_amount DESC;

-- 5) Aynı tedarikçiye aynı gün kesilmiş fatura grupları: olası bölme sinyali.
-- Her kayıt kendi limitinin altında olsa da toplamın en yüksek tekil limiti aşıp aşmadığına bakar.
SELECT vendor_id, invoice_date, COUNT(*) AS fatura_sayisi,
       ROUND(SUM(gross_amount), 2) AS gunluk_toplam,
       MIN(approval_limit) AS en_dusuk_limit,
       MAX(approval_limit) AS en_yuksek_limit,
       GROUP_CONCAT(invoice_id ORDER BY invoice_id) AS invoice_ids
FROM invoices
GROUP BY vendor_id, invoice_date
HAVING COUNT(*) > 1
   AND COUNT(DISTINCT vendor_invoice_no) = COUNT(*)
   AND SUM(CASE WHEN gross_amount > approval_limit THEN 1 ELSE 0 END) = 0
   AND SUM(gross_amount) > MAX(approval_limit)
ORDER BY gunluk_toplam DESC;

-- 6) Genel kontrol özeti
SELECT COUNT(*) AS toplam_fatura,
       SUM(paid_amount > 0) AS odeme_yapilan,
       SUM(NULLIF(TRIM(approved_by), '') IS NULL) AS onay_alani_bos_kayit,
       SUM(gross_amount > approval_limit) AS limit_asimi,
       SUM(po_id IS NULL) AS siparissiz_kayit
FROM invoices;
