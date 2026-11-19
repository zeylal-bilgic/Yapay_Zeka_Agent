# MySQL Workbench'e CSV aktarımı

1. `01_schema.sql` dosyasını Workbench'te açıp çalıştırın. Soldaki şemaları yenileyip `sap_audit_lab` şemasını seçin.
2. `purchase_orders` ve `invoices` tablolarını oluşturun. Önce sipariş CSV'si, sonra fatura CSV'si yüklenmelidir; faturaların `po_id` alanı sipariş tablosuna bağlanır.
3. Workbench **Table Data Import Wizard** ile `data/purchase_orders.csv` dosyasını seçin. Var olan `purchase_orders` tablosuna aktarın. Alan türlerinin `DATE`, `DECIMAL`, `VARCHAR` olarak eşleştiğini ön izlemede kontrol edin.
4. Aynı işlemi `data/invoices.csv` için `invoices` tablosunda yapın. CSV başlıklarının SQL alan adlarıyla aynı olduğundan emin olun.
5. Bu örnekleri tutarlı taşımak için baştaki/sondaki boşlukları temizleyin, boş alanları SQL `NULL` olarak aktarın, `invoice_id` ve `po_id` için tekrarlanan/boş değer olmadığını kontrol edin.
6. `02_audit_queries.sql` içindeki sorguları birer birer çalıştırın. Sorgu sonucunu, sorgunun sorduğu soruyla birlikte not edin.

İçe aktarma sihirbazı sürüme göre farklı ekranlar gösterebilir. CSV satır sayısını ve MySQL tablo satır sayısını karşılaştırmadan sonuca güvenmeyin. Bu klasörde veri üretici de vardır; yeniden üretim yaparsanız önceki CSV'lerin üzerine yazabilirsiniz.
