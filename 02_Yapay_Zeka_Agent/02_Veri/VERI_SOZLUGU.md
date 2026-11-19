# Sentetik veri sözlüğü

## invoices.csv

Her satır bir örnek tedarikçi faturasıdır. Gerçek şirket verisi içermez.

| Alan | Açıklama |
|---|---|
| invoice_id | Proje içinde üretilmiş fatura kayıt numarası |
| vendor_id | Sentetik tedarikçi kodu |
| vendor_invoice_no | Tedarikçinin fatura referansını temsil eden sentetik numara |
| po_id | İlişkili satın alma siparişi; bulunmayanlarda boş |
| invoice_date | Fatura tarihi |
| due_date | Vade tarihi |
| gross_amount | Brüt fatura tutarı |
| currency | Para birimi; simülasyonda TRY |
| approved_by | Sentetik onaylayan kodu; onay yoksa boş |
| approval_limit | Onaylayanın temsili limit değeri |
| approved_at | Onay tarihi; onay yoksa boş |
| paid_amount | Ödenen tutar |
| payment_date | Ödeme tarihi; ödenmemişse boş |
| payment_reference | Sentetik ödeme referansı |
| document_status | Belge durumu |

## purchase_orders.csv

Her satır bir sentetik satın alma siparişini ve beklenen brüt tutarını verir. Fatura-sipariş karşılaştırması için `po_id` üzerinden ilişkilendirilir.

## scenario_truth.csv

Örnek veri üreticisinin kasıtlı olarak eklediği senaryo etiketlerini gösterir. Ajanın kontrol fonksiyonları bu dosyayı **okumaz**. Bu dosya yalnızca sentetik örneklerin hangi kontrolü göstermek üzere eklendiğini açıklamak için vardır. Bu etiketler gerçek dünyada hile kanıtı anlamına gelmez.

## Üretilen kontrol senaryoları

- Aynı tedarikçi ve fatura referansının birden fazla kayıtta görülmesi
- Fatura ile sipariş tutarının belirlenen toleransın üzerinde ayrışması
- Fatura tutarının onay limitini geçmesi
- Onay kaydı bulunmadan ödeme yapılmış olması
- Aynı tedarikçi ve günde birden çok faturanın ayrı ayrı limitin altında, toplamda limitin üzerinde olması (yalnızca inceleme ipucu)

Tutar farkı, kayıt hatası, kur farkı, kısmi teslimat, iade, düzeltme faturası veya süreç istisnası gibi masum bir açıklamaya sahip olabilir. Bulgular tek başına usulsüzlük kanıtlamaz.
