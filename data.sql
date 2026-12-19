INSERT INTO ogrenci (ogrenci_no, ad, soyad, bolum, sinif, iletisim_eposta) VALUES
('2023001', 'Ahmet', 'Yılmaz', 'Bilgisayar Müh.', 2, 'ahmet@ogr.edu.tr'),
('2023002', 'Ayşe', 'Kaya', 'Bilgisayar Müh.', 2, 'ayse@ogr.edu.tr'),
('2023003', 'Mehmet', 'Demir', 'Elektrik Müh.', 3, 'mehmet@ogr.edu.tr'),
('2024001', 'Elif', 'Çelik', 'Endüstri Müh.', 1, 'elif@ogr.edu.tr'),
('2022001', 'Can', 'Aslan', 'Bilgisayar Müh.', 4, 'can@ogr.edu.tr');


INSERT INTO ders (ders_kodu, ders_adi, akts, teorik_saat, uygulama_saat, acan_bolum, mufredat_sinif, yariyil, ders_turu) VALUES
('BIL101', 'Programlamaya Giriş', 6, 3, 2, 'Bilgisayar Müh.', 1, 1, 'Zorunlu'),
('BIL201', 'Veri Yapıları', 7, 3, 0, 'Bilgisayar Müh.', 2, 3, 'Zorunlu'),
('BIL202', 'Veri Tabanı Yönetimi', 8, 4, 2, 'Bilgisayar Müh.', 2, 4, 'Zorunlu'),
('MAT101', 'Matematik I', 5, 4, 0, 'Temel Bilimler', 1, 1, 'Zorunlu'),
('EEM211', 'Devre Analizi', 6, 3, 2, 'Elektrik Müh.', 2, 3, 'Zorunlu'),
('END102', 'Endüstri Müh. Giriş', 4, 2, 0, 'Endüstri Müh.', 1, 2, 'Zorunlu'),
('SEC301', 'Yapay Zekaya Giriş', 5, 3, 0, 'Bilgisayar Müh.', 3, 5, 'Seçmeli'),
('BIL401', 'Bitirme Projesi', 10, 0, 4, 'Bilgisayar Müh.', 4, 7, 'Zorunlu');

INSERT INTO ders_onkosul (ders_kodu, onkosul_ders_kodu) VALUES
('BIL201', 'BIL101'), 
('BIL202', 'BIL201'), 
('SEC301', 'BIL101'), 
('BIL401', 'BIL202'); 


-- DÖNEM 1: 2025-Güz (Geçmiş Dönem - Notlar Girilmiş)
INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu) VALUES
-- Ahmet'in Geçmişi: Zincirdeki ilk dersi (BIL101) geçti, ama ara ders olan BIL201'i almadı/geçemedi.
-- (Hocanın "Önkoşul ihlali testi" için istediği özel altyapı)
('2023001', 'BIL101', '2025-Güz', 75), 
('2023001', 'MAT101', '2025-Güz', 60),

-- Ayşe'nin Geçmişi: Zincirdeki A ve B derslerini başarıyla geçti.
('2023002', 'BIL101', '2025-Güz', 85),
('2023002', 'BIL201', '2025-Güz', 90),

-- Mehmet'in Geçmişi
('2023003', 'MAT101', '2025-Güz', 80),
('2023003', 'EEM211', '2025-Güz', 45), -- Kaldı

-- Can'ın Geçmişi
('2022001', 'BIL101', '2025-Güz', 70),
('2022001', 'BIL201', '2025-Güz', 75);


-- DÖNEM 2: 2026-Bahar (Aktif Dönem - Notlar Boş/NULL)
INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu) VALUES
-- Elif'in Aktif Kayıtları (İlk sınıf öğrencisi)
('2024001', 'MAT101', '2026-Bahar', NULL),
('2024001', 'END102', '2026-Bahar', NULL),

-- Ayşe'nin Aktif Kayıtları
('2023002', 'BIL202', '2026-Bahar', NULL), -- BIL201'i geçtiği için buna kaydolabildi.

-- Can'ın Aktif Kayıtları: 30 AKTS Sınırına Kasıtlı Olarak Yaklaştırıyoruz!
-- Aldığı dersler: BIL202 (8 AKTS) + EEM211 (6 AKTS) + BIL401 (10 AKTS) = Toplam 24 AKTS.
-- (Hocanın "30 AKTS testi" için istediği özel altyapı. Üzerine 7 AKTS eklenirse hata verecek.)
('2022001', 'BIL202', '2026-Bahar', NULL), -- 8 AKTS
('2022001', 'EEM211', '2026-Bahar', NULL), -- 6 AKTS
('2022001', 'BIL401', '2026-Bahar', NULL), -- 10 AKTS

-- Toplamı 15 kayda tamamlamak için ekstra aktif kayıtlar:
('2023003', 'BIL101', '2026-Bahar', NULL),
('2023001', 'END102', '2026-Bahar', NULL);
