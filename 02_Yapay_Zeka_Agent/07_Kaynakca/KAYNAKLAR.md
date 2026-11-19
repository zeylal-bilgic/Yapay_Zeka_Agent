# Kavramsal ve teknik kaynaklar

Bu prototip gerçek SAP sistemiyle bağlantı kurmaz. Aşağıdaki belgeler, kavramları ve örnek entegrasyonların nasıl çalışabildiğini anlamak için kullanılmıştır; örnek veri ve alanlar bu projede sentetiktir.

1. SAP Help Portal, **Read Complete Invoice Data without Purchase Order**: tedarikçi faturasının SAP S/4HANA'da API üzerinden okunmasına dair ürün belgesi. https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/91af7f8d3acd47da90d33aaacfcd0d59/3bb8a411f6aa4760925b19f8db31dcd1.html?locale=en-US
2. SAP Help Portal, **Supplier Invoice – OData V2**: tedarikçi faturası API'sinin kapsamı ve alanları. https://help.sap.com/docs/SAP_S4HANA_CLOUD/bb9f1469daf04bd894ab2167f8132a1a/7bc52558ef790a02e10000000a44147b.html
3. OpenAI API Documentation, **Function calling**: bir modelin uygulamanın sunduğu tanımlı araç/işlev çağrısı istemesine ilişkin teknik açıklama. Bu projede fikir olarak kullanılmıştır; çalışma modu yapılandırılabilir OpenAI uyumlu Chat Completions uç noktasıdır. https://developers.openai.com/api/docs/guides/function-calling
4. OpenAI API Documentation, **Text generation**: API ile metin üretimine genel bakış. https://developers.openai.com/api/docs/guides/text
5. Financial Reporting Council, **Generative and Agentic AI Guidance**: denetimde üretken ve ajanlı yapay zekâ riskleri, uygun güven düzeyi ve mesleki yargı üzerine rehber. 30 Mart 2026. https://www.frc.org.uk/library/standards-codes-policy/audit-assurance-and-ethics/guidance/ai-in-audit/
6. Türkiye Kişisel Verileri Koruma Kurumu, **İşverenler tarafından çalışanlara tahsis edilen kurumsal e-posta hesapları başta olmak üzere iletişim kanallarının denetlenmesinde uyulması gereken usul ve esaslar hakkında İlke Kararı**: kurumsal iletişim denetimine ilişkin amaç, bilgilendirme ve orantılılık bağlamı. https://www.kvkk.gov.tr/Icerik/9044/isverenler-tarafindan-calisanlara-tahsis-edilen-kurumsal-e-posta-hesaplari-basta-olmak-uzere-isin-yurutulmesi-amaciyla-kullanilan-iletisim-kanallarinin-denetlenmesinde-uyulmasi-gereken-usul-ve-esaslar-hakkinda-kurulun-16-09-2026-tarihli-ve-2026-2035-sayili-ilke-karari-hk

Kaynaklara erişim tarihi: 5 Kasım 2026.

## Veri kaynağı açıklaması

`data/invoices.csv`, `data/purchase_orders.csv` ve `data/scenario_truth.csv` bu proje klasöründeki `python/generate_data.py` ile sabit bir rastgelelik tohumu kullanılarak üretilir. Bunlar dışarıdan alınmış gerçek işlem kayıtları değildir. Alan adları eğitim amacıyla SAP-benzeri tutulmuştur; SAP ürün şemalarının yerine geçmez.
