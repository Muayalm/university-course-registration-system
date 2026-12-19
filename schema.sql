CREATE TABLE ogrenci (
    ogrenci_no VARCHAR(15) PRIMARY KEY,
    ad VARCHAR(50) NOT NULL,
    soyad VARCHAR(50) NOT NULL,
    bolum VARCHAR(50) NOT NULL,
    sinif SMALLINT NOT NULL,
    iletisim_eposta VARCHAR(100) NOT NULL UNIQUE,
    CONSTRAINT chk_sinif CHECK (sinif IN (1, 2, 3, 4)),
    CONSTRAINT chk_eposta_format CHECK (iletisim_eposta ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

CREATE TABLE ders (
    ders_kodu VARCHAR(10) PRIMARY KEY,
    ders_adi VARCHAR(100) NOT NULL,
    akts SMALLINT NOT NULL,
    teorik_saat SMALLINT NOT NULL DEFAULT 0,
    uygulama_saat SMALLINT NOT NULL DEFAULT 0,
    acan_bolum VARCHAR(50) NOT NULL,
    mufredat_sinif SMALLINT NOT NULL,
    yariyil SMALLINT NOT NULL,
    ders_turu VARCHAR(10) NOT NULL,
    CONSTRAINT chk_ders_turu CHECK (ders_turu IN ('Zorunlu', 'Seçmeli')),
    CONSTRAINT chk_akts CHECK (akts > 0)
);

CREATE TABLE ders_kayit (
    kayit_id SERIAL PRIMARY KEY,
    ogrenci_no VARCHAR(15) REFERENCES ogrenci(ogrenci_no) ON DELETE CASCADE ON UPDATE CASCADE,
    ders_kodu VARCHAR(10) REFERENCES ders(ders_kodu) ON DELETE CASCADE ON UPDATE CASCADE,
    donem VARCHAR(10) NOT NULL,
    basari_notu SMALLINT,
    CONSTRAINT chk_basari_notu CHECK (basari_notu >= 0 AND basari_notu <= 100),
    CONSTRAINT uq_ogrenci_ders_donem UNIQUE (ogrenci_no, ders_kodu, donem)
);

CREATE TABLE ders_onkosul (
    ders_kodu VARCHAR(10) REFERENCES ders(ders_kodu) ON DELETE CASCADE ON UPDATE CASCADE,
    onkosul_ders_kodu VARCHAR(10) REFERENCES ders(ders_kodu) ON DELETE CASCADE ON UPDATE CASCADE,
    PRIMARY KEY (ders_kodu, onkosul_ders_kodu),
    CONSTRAINT chk_kendi_kendine_onkosul CHECK (ders_kodu <> onkosul_ders_kodu)
);


CREATE INDEX idx_ders_kayit_ogrenci ON ders_kayit(ogrenci_no);
CREATE INDEX idx_ders_kayit_ders ON ders_kayit(ders_kodu);
CREATE INDEX idx_ders_onkosul_onkosul ON ders_onkosul(onkosul_ders_kodu);


CREATE OR REPLACE FUNCTION fn_kontrol_akts_ve_ders_siniri()
RETURNS TRIGGER AS $$
DECLARE
    v_toplam_akts INT := 0;
    v_ders_sayisi INT := 0;
    v_eklenecek_akts INT;
BEGIN
    SELECT akts INTO v_eklenecek_akts FROM ders WHERE ders_kodu = NEW.ders_kodu;

    SELECT COALESCE(SUM(d.akts), 0), COUNT(dk.kayit_id)
    INTO v_toplam_akts, v_ders_sayisi
    FROM ders_kayit dk
    JOIN ders d ON dk.ders_kodu = d.ders_kodu
    WHERE dk.ogrenci_no = NEW.ogrenci_no AND dk.donem = NEW.donem;

    IF (v_toplam_akts + v_eklenecek_akts) > 30 THEN
        RAISE EXCEPTION 'İhlal: Öğrenci bir dönemde en fazla 30 AKTS alabilir! (Mevcut: %, Eklenen: %)', v_toplam_akts, v_eklenecek_akts;
    END IF;

    IF (v_ders_sayisi + 1) > 6 THEN
        RAISE EXCEPTION 'İhlal: Öğrenci bir dönemde en fazla 6 ders alabilir!';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_ders_kayit_sinir_kontrol
BEFORE INSERT ON ders_kayit
FOR EACH ROW
EXECUTE FUNCTION fn_kontrol_akts_ve_ders_siniri();


CREATE OR REPLACE FUNCTION fn_kontrol_onkosul_basari()
RETURNS TRIGGER AS $$
DECLARE
    r_onkosul RECORD;
    v_gecme_notu INT;
BEGIN
    FOR r_onkosul IN (SELECT onkosul_ders_kodu FROM ders_onkosul WHERE ders_kodu = NEW.ders_kodu) LOOP
        
        SELECT basari_notu INTO v_gecme_notu
        FROM ders_kayit
        WHERE ogrenci_no = NEW.ogrenci_no AND ders_kodu = r_onkosul.onkosul_ders_kodu
        ORDER BY donem DESC
        LIMIT 1;

        IF v_gecme_notu IS NULL OR v_gecme_notu < 50 THEN
            RAISE EXCEPTION 'İhlal: Önkoşul dersi (%) başarıyla tamamlanmamış (Not: %). Kayıt reddedildi.', 
                r_onkosul.onkosul_ders_kodu, COALESCE(v_gecme_notu::text, 'Hiç Alınmadı');
        END IF;
    END LOOP;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_ders_kayit_onkosul_kontrol
BEFORE INSERT ON ders_kayit
FOR EACH ROW
EXECUTE FUNCTION fn_kontrol_onkosul_basari();
