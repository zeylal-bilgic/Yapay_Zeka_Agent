# SAP finans kayıtları için denetim destek ajanı

Bu klasör, **tamamı sentetik verilerle** çalışan eğitim amaçlı bir denetim destek prototipidir. Gerçek bir SAP sistemine, gerçek şirkete, gerçek çalışana veya banka hesabına bağlanmaz. Prototip yalnızca geleneksel tedarikçi faturası, satın alma siparişi, onay ve ödeme alanlarını kullanır.

## Bu proje neyi gösteriyor?

Python kuralları, SQL sorguları ve isteğe bağlı bir dil modeli bir arada çalışarak kayıtları inceler; yinelenen fatura referansı, sipariş tutarı farkı, onay limitini aşma ve onay kaydı bulunmaması gibi **inceleme sinyalleri** üretir. Ajan, bulgularına göre izin verilen sonraki kontrolleri seçebilir. İnsan denetçi kanıtı inceler ve karar verir. Sistem kimseyi suçlu ilan etmez, ceza önermez, ödeme durdurmaz ve kayıt değiştirmez.

## Hızlı başlangıç

1. `data/` içindeki CSV dosyalarının örnek sentetik kayıtlar olduğunu inceleyin.
2. Python 3.10 veya üstüyle proje kökünde `python python/audit_agent.py` çalıştırın. Bu mod API anahtarı olmadan kural tabanlı bir örnek rapor verir.
3. SQL'i MySQL Workbench'te çalıştırmak için önce `sql/01_schema.sql`, sonra `sql/02_audit_queries.sql` dosyasını kullanın. `sql/03_csv_import_notes.md` CSV aktarımını anlatır.
4. İsteğe bağlı model denemesi için `python/.env.example` dosyasındaki açıklamaları okuyun. Gerçek anahtarınızı `.env` dosyasında saklayın; sohbete veya GitHub'a koymayın. Bu prototip anahtarı otomatik yüklemez; önce ortam değişkenleri olarak tanımlamanız gerekir.
5. Sonuç tablosu ve KPI'lar `excel/Denetim_Ozeti.xlsx` içinde yer alır.
6. Baştan sona öğrenme ve sunum anlatımı için `guide/Proje_Rehberi.docx` ve `presentation/SAP_Finans_Denetim_Destek_Ajani_Sunumu.pptx` dosyalarını açın.

## Dosyalar

- `data/invoices.csv`: 5.000 temel sentetik fatura kaydı ve yinelenen fatura senaryosunu göstermek için eklenmiş 12 satır; toplam 5.012 kayıt
- `data/purchase_orders.csv`: sentetik sipariş kontrol tutarları
- `data/scenario_truth.csv`: eğitim senaryolarına eklenen bilinen örnekler; analiz girdisi olarak kullanılmamalı, sadece kural kontrollerini açıklamak için
- `python/audit_agent.py`: kural kontrolleri ve kısıtlı, isteğe bağlı LLM araç döngüsü
- `sql/`: MySQL tablo tanımları, analiz sorguları ve içe aktarma adımları
- `excel/Denetim_Ozeti.xlsx`: özet KPI, kontrol sonuçları ve sentetik kayıt örnekleri
- `guide/Proje_Rehberi.docx`: kavramlar, kurulum, adım adım kullanım ve mülakat anlatımı
- `presentation/SAP_Finans_Denetim_Destek_Ajani_Sunumu.pptx`: düzenlenebilir 10 slaytlık proje sunumu

## Verilerin kökeni

Kayıtlar bu proje için Python ile oluşturulmuştur; bir kamu veri kümesinden indirilmemiş ve SAP'den çıkarılmamıştır. SAP alanlarının örnek yapısı SAP'nin tedarikçi faturası belgelerinden esinlenen temsili bir şemadır. Tablolar gerçek SAP alan eşlemesi ya da gerçek entegrasyon iddiası değildir.

## Güvenli kullanım ilkeleri

- İlk çalıştırmada `rules` modu kullanılır; LLM anahtarı gerekmez.
- SQL kontrolleri yalnızca `SELECT` sorgularıdır. Python tarafındaki işlevler veri değiştirmez.
- LLM'ye gönderilen veri daraltılır: e-posta, ad, adres, banka hesabı, personel kimliği gibi kişisel alanlar proje şemasında yoktur.
- LLM metin üretir ve izin verilen kontrolleri çağırabilir; hesaplar/karşılaştırmalar deterministik kodla yapılır.
- Risk puanı, suçluluk veya hile olasılığı değildir. Sinyallerin her biri insan tarafından doğrulanmalıdır.
- Kurumsal bir sistemde kullanım için hukuk, bilgi güvenliği, iç denetim ve veri koruma onayı; yetkilendirme, kayıt izi, erişim kontrolü, veri minimizasyonu ve test gerekir.

## Proje sınırı

Bu, yerel bilgisayarda öğrenme prototipidir. Canlı SAP bağlantısı, üretim güvenliği, otomatik yaptırım veya denetim standardına uygunluk sağlamaz. LLM yapılandırması isteğe bağlıdır ve ağ/API kullanımında ücret doğurabilir.
