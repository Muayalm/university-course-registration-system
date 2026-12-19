INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu) 
VALUES ('2024001', 'MAT101', '2026-Bahar', NULL);

-- [BEKLENEN DAVRANIŞ]: HATA VERMELİDİR. 
-- Tablo tanımındaki UNIQUE (uq_ogrenci_ders_donem) kısıtı devreye girer.
-- PostgreSQL "duplicate key value violates unique constraint" hatası fırlatır ve kaydı engeller.


INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu) 
VALUES ('2023001', 'BIL202', '2026-Bahar', NULL);

-- [BEKLENEN DAVRANIŞ]: HATA VERMELİDİR.
-- Yazdığımız 'trg_ders_kayit_on-- "İhlal: Öğrenci bir dönemde en fazla 30 AKTS alabilir!" istisnasını fırlatır ve işlemi bloklar.kosul_kontrol' tetikleyicisi (trigger) anında devreye girer.
-- "İhlal: Önkoşul dersi (BIL201) başarıyla tamamlanmamış (Not: Hiç Alınmadı)" mesajıyla işlemi iptal eder.


INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu) 
VALUES ('2022001', 'BIL201', '2026-Bahar', NULL);

-- [BEKLENEN DAVRANIŞ]: HATA VERMELİDİR.
-- Yazdığımız 'trg_ders_kayit_sinir_kontrol' tetikleyicisi (trigger) devreye girer.
