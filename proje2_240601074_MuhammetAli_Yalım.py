import psycopg
from psycopg import rows

def veritabani_baglantisi_kur():
    try:
        conn = psycopg.connect(
            host="127.0.0.1",
            port="5432",
            dbname="postgres",
            user="postgres",
            password="1234",  # Şifreni yazmayı unutma
        )
        return conn
    except Exception as e:
        print(f"❌ Veri tabanı bağlantı hatası: {e}")
        return None

# =======================================================================
# [1] Yeni Öğrenci Ekle
# =======================================================================
def ogrenci_ekle(conn):
    print("\n--- 👤 Yeni Öğrenci Ekleme Ekranı ---")
    ogrenci_no = input("Öğrenci Numarası: ").strip()
    ad = input("Adı: ").strip()
    soyad = input("Soyadı: ").strip()
    bolum = input("Bölümü: ").strip()
    
    try:
        sinif = int(input("Sınıfı (1/2/3/4): "))
        if sinif not in [1, 2, 3, 4]:
            print("❌ Hata: Sınıf sadece 1, 2, 3 veya 4 olabilir!")
            return
    except ValueError:
        print("❌ Hata: Sınıf için sayısal bir değer girmelisiniz!")
        return
        
    iletisim_eposta = input("E-posta Adresi: ").strip()

    try:
        with conn.cursor() as cur:
            #güvenli parametreli sorgu (%s) kullanımı
            sorgu = """
                INSERT INTO ogrenci (ogrenci_no, ad, soyad, bolum, sinif, iletisim_eposta)
                VALUES (%s, %s, %s, %s, %s, %s);
            """
            cur.execute(sorgu, (ogrenci_no, ad, soyad, bolum, sinif, iletisim_eposta))
        conn.commit() # Veriyi kalıcı olarak diske işliyoruz
        print(f"✅ {ogrenci_no} numaralı öğrenci başarıyla sisteme eklendi.")
    except psycopg.errors.UniqueViolation:
        conn.rollback() # Hata durumunda işlemi geri alıyoruz ki sistem kilitlenmesin
        print("❌ Hata: Bu öğrenci numarası veya e-posta adresi sistemde zaten mevcut (UNIQUE İhlali)!")
    except Exception as e:
        conn.rollback()
        print(f"❌ Beklenmedik bir hata oluştu: {e}")

# =======================================================================
# [2] Yeni Ders Ekle
# =======================================================================
def ders_ekle(conn):
    print("\n--- 📚 Yeni Ders Tanımlama Ekranı ---")
    ders_kodu = input("Ders Kodu (Örn: BIL202): ").strip()
    ders_adi = input("Ders Adı: ").strip()
    
    try:
        akts = int(input("AKTS Değeri: "))
        teorik_saat = int(input("Teorik Saat: "))
        uygulama_saat = int(input("Uygulama Saat: "))
        mufredat_sinif = int(input("Müfredat Sınıfı (1/2/3/4): "))
        yariyil = int(input("Yarıyıl (1-8): "))
    except ValueError:
        print("❌ Hata: Sayısal alanlara harf giremezsiniz!")
        return

    acan_bolum = input("Dersi Açan Bölüm: ").strip()
    ders_turu = input("Ders Türü (Zorunlu/Seçmeli): ").strip()

    try:
        with conn.cursor() as cur:
            sorgu = """
                INSERT INTO ders (ders_kodu, ders_adi, akts, teorik_saat, uygulama_saat, acan_bolum, mufredat_sinif, yariyil, ders_turu)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            cur.execute(sorgu, (ders_kodu, ders_adi, akts, teorik_saat, uygulama_saat, acan_bolum, mufredat_sinif, yariyil, ders_turu))
        conn.commit()
        print(f"✅ {ders_kodu} kodlu ders başarıyla sisteme tanımlandı.")
    except psycopg.errors.UniqueViolation:
        conn.rollback()
        print("❌ Hata: Bu ders kodu sistemde zaten mevcut!")
    except Exception as e:
        conn.rollback()
        print(f"❌ Hata: Ders eklenemedi. {e}")

# =======================================================================
# [3] Öğrenci Derse Kayıt Et 
# =======================================================================
def ogrenci_derse_kaydet(conn):
    print("\n--- 📝 Öğrenci Ders Kayıt Ekranı ---")
    ogrenci_no = input("Öğrenci Numarası: ").strip()
    ders_kodu = input("Ders Kodu: ").strip()
    donem = input("Dönem (Örn: 2026-Bahar): ").strip()

    try:
        with conn.cursor() as cur:
            sorgu = """
                INSERT INTO ders_kayit (ogrenci_no, ders_kodu, donem, basari_notu)
                VALUES (%s, %s, %s, NULL);
            """
            cur.execute(sorgu, (ogrenci_no, ders_kodu, donem))
        conn.commit()
        print(f"✅ Kayıt Başarılı: {ogrenci_no} öğrencisi {donem} döneminde {ders_kodu} dersine kaydoldu.")
    except psycopg.errors.RaiseException as e:
        #Yazdığımız trigger hata fırlatırsa burası yakalar
        conn.rollback()
        print(f"\n🚨 VERİ TABANI KURAL İHLALİ REDDİ:")
        print(f"👉 {e.diag.message_primary}")
    except psycopg.errors.UniqueViolation:
        conn.rollback()
        print("❌ İhlal: Bu öğrenci bu dersi bu dönem zaten seçmiş!")
    except psycopg.errors.ForeignKeyViolation:
        conn.rollback()
        print("❌ Hata: Girilen öğrenci numarası veya ders kodu veri tabanında bulunamadı!")
    except Exception as e:
        conn.rollback()
        print(f"❌ Kayıt sırasında hata oluştu: {e}")

# =======================================================================
# [4] Öğrenci Ders Kaydı Sil
# =======================================================================
def ogrenci_ders_kaydi_sil(conn):
    print("\n--- 🗑️ Ders Kaydı Silme Ekranı ---")
    ogrenci_no = input("Öğrenci Numarası: ").strip()
    ders_kodu = input("Ders Kodu: ").strip()
    donem = input("Dönem (Örn: 2026-Bahar): ").strip()

    try:
        with conn.cursor() as cur:
            sorgu = """
                DELETE FROM ders_kayit 
                WHERE ogrenci_no = %s AND ders_kodu = %s AND donem = %s;
            """
            cur.execute(sorgu, (ogrenci_no, ders_kodu, donem))
            row_count = cur.rowcount # Silinen satır sayısını alır
            
        conn.commit()
        if row_count > 0:
            print(f"✅ {ogrenci_no} numaralı öğrencinin {donem} dönemindeki {ders_kodu} ders kaydı silindi.")
        else:
            print("⚠️ Uyarı: Girilen bilgilere uygun bir ders kaydı bulunamadı, hiçbir şey silinmedi.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Silme işlemi sırasında hata oluştu: {e}")


# =======================================================================
# [5] Tüm Öğrencileri Listele
# =======================================================================
def tum_ogrencileri_listele(conn):
    print("\n--- 📋 Sistemdeki Tüm Öğrenciler Listesi ---")
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT ogrenci_no, ad, soyad, bolum, sinif, iletisim_eposta FROM ogrenci ORDER BY ogrenci_no;")
            ham_veriler = cur.fetchall()
            
        if not ham_veriler:
            print("Sistemde kayıtlı öğrenci bulunmamaktadır.")
            return

        # Formatlı başlık yapısı
        baslik = f"{'Öğr. No':<10} | {'Adı':<12} | {'Soyadı':<12} | {'Bölümü':<18} | {'Sınıf':<5} | {'E-Posta'}"
        print(baslik)
        print("-" * len(baslik))
        
        for satir in ham_veriler:
            # Sürücünün özel nesnesini saf Python tuple yapısına dönüştürüyoruz:
            ogr = tuple(satir)
            
            # Artık dümdüz bir tuple olduğu için indekslerle hatasızca okuyoruz
            ogr_no = str(ogr[0])
            ad = str(ogr[1])
            soyad = str(ogr[2])
            bolum = str(ogr[3])
            sinif = str(ogr[4])
            eposta = str(ogr[5])
            
            print(f"{ogr_no:<10} | {ad:<12} | {soyad:<12} | {bolum:<18} | {sinif:<5} | {eposta}")
            
    except Exception as e:
        print(f"❌ Listeleme hatası: {e}")




# =======================================================================
# [Rapor 4.1] Sınıf Listesi Raporu
# =======================================================================
def sinif_listesi_raporu(conn):
    print("\n--- 📋 4.1. Sınıf Listesi Raporu ---")
    ders_kodu = input("Ders Kodunu Giriniz (Örn: BIL101): ").strip()
    donem = input("Dönem Bilgisini Giriniz (Örn: 2026-Bahar): ").strip()
    
    try:
        with conn.cursor() as cur:
            # SQL Enjeksiyonuna karşı %s yapılı parametreli sorgu
            sorgu = """
                SELECT o.ogrenci_no, o.ad, o.soyad, o.bolum
                FROM ders_kayit dk
                INNER JOIN ogrenci o ON dk.ogrenci_no = o.ogrenci_no
                WHERE dk.ders_kodu = %s AND dk.donem = %s
                ORDER BY o.soyad ASC;
            """
            cur.execute(sorgu, (ders_kodu, donem))
            ham_veriler = cur.fetchall()
            
        if not ham_veriler:
            print(f"⚠️ {donem} döneminde {ders_kodu} dersine kayıtlı hiçbir öğrenci bulunamadı.")
            return

        print(f"\n📊 {ders_kodu} - {donem} Dönemi Kayıtlı Öğrenci Listesi")
        print("-" * 60)
        print(f"{'Öğr. No':<10} | {'Adı':<12} | {'Soyadı':<12} | {'Bölümü'}")
        print("-" * 60)
        
        for satir in ham_veriler:
            ogr = tuple(satir) # Tuple veri tipi güvenliği
            print(f"{str(ogr[0]):<10} | {str(ogr[1]):<12} | {str(ogr[2]):<12} | {str(ogr[3])}")
            
    except Exception as e:
        print(f"❌ Sınıf listesi raporu alınırken hata oluştu: {e}")


# =======================================================================
# [Rapor 4.2] Öğrenci Transkript Raporu
# =======================================================================
def ogrenci_transkripti_raporu(conn):
    print("\n--- 🎓 4.2. Öğrenci Transkript Raporu ---")
    ogrenci_no_girdi = input("Transkripti üretilecek Öğrenci Numarasını Giriniz: ").strip()
    
    try:
        with conn.cursor() as cur:
            # 1. Önce öğrencinin varlığını ve temel bilgilerini kontrol edelim (ogrenci_no'yu da çekiyoruz ki indeksler tam otursun)
            cur.execute("SELECT ogrenci_no, ad, soyad, bolum FROM ogrenci WHERE ogrenci_no = %s;", (ogrenci_no_girdi,))
            ogr_kontrol = cur.fetchone()
            
            if not ogr_kontrol:
                print("❌ Hata: Bu numaraya sahip bir öğrenci sistemde bulunamadı!")
                return
                
            ogr_bilgi = tuple(ogr_kontrol)
            
            # 2. Öğrencinin aldığı tüm dersleri dönemlerine göre kronolojik çekelim
            sorgu = """
                SELECT dk.donem, dk.ders_kodu, d.ders_adi, d.akts, dk.basari_notu
                FROM ders_kayit dk
                INNER JOIN ders d ON dk.ders_kodu = d.ders_kodu
                WHERE dk.ogrenci_no = %s
                ORDER BY dk.donem ASC, dk.ders_kodu ASC;
            """
            cur.execute(sorgu, (ogrenci_no_girdi,))
            kayitlar = cur.fetchall()
            
        print(f"\n======================================================================")
        print(f"🎓 RESMİ OLMAYAN TRANSKRİPT BELGESİ")
        print(f"======================================================================")
        print(f"Öğrenci No : {ogr_bilgi[0]}")
        print(f"Adı Soyadı : {ogr_bilgi[1]} {ogr_bilgi[2]}")
        print(f"Bölümü     : {ogr_bilgi[3]}")
        print(f"======================================================================")
        
        if not kayitlar:
            print("⚠️ Bu öğrenciye ait henüz hiçbir ders kaydı bulunmamaktadır.")
            print(f"======================================================================")
            return

        gecerli_donem = ""
        donem_akts = 0
        donem_not_agirlikli_toplam = 0
        donem_notu_olan_akts = 0
        
        genel_akts = 0
        genel_not_agirlikli_toplam = 0
        genel_notu_olan_akts = 0

        for satir in kayitlar:
            k = tuple(satir)
            donem = str(k[0])
            ders_kodu = str(k[1])
            ders_adi = str(k[2])
            akts = int(k[3])
            basari_notu = k[4] if k[4] is None else float(k[4])

            if gecerli_donem != "" and donem != gecerli_donem:
                print(f"-" * 70)
                donem_ort = donem_not_agirlikli_toplam / donem_notu_olan_akts if donem_notu_olan_akts > 0 else 0.0
                print(f"📊 {gecerli_donem} ÖZETİ -> Toplam AKTS: {donem_akts} | Dönem Ortalaması: {donem_ort:.2f}")
                print(f"=" * 70)
                donem_akts = 0
                donem_not_agirlikli_toplam = 0
                donem_notu_olan_akts = 0

            if donem != gecerli_donem:
                gecerli_donem = donem
                print(f"\n📅 DÖNEM: {gecerli_donem}")
                print(f"-" * 70)
                print(f"{'Ders Kodu':<9} | {'Ders Adı':<30} | {'AKTS':<4} | {'Başarı Notu'}")
                print(f"-" * 70)

            not_str = "Devam Ediyor (NULL)" if basari_notu is None else f"{basari_notu:.2f}"
            print(f"{ders_kodu:<9} | {ders_adi:<30} | {akts:<4} | {not_str}")

            donem_akts += akts
            genel_akts += akts
            
            if basari_notu is not None:
                donem_not_agirlikli_toplam += (basari_notu * akts)
                donem_notu_olan_akts += akts
                genel_not_agirlikli_toplam += (basari_notu * akts)
                genel_notu_olan_akts += akts

        if gecerli_donem != "":
            print(f"-" * 70)
            donem_ort = donem_not_agirlikli_toplam / donem_notu_olan_akts if donem_notu_olan_akts > 0 else 0.0
            print(f"📊 {gecerli_donem} ÖZETİ -> Toplam AKTS: {donem_akts} | Dönem Ortalaması: {donem_ort:.2f}")
            print(f"=" * 70)

        gpa = genel_not_agirlikli_toplam / genel_notu_olan_akts if genel_notu_olan_akts > 0 else 0.0
        print(f"\n🌟 GENEL DURUM ÖZETİ (GPA / AGNO)")
        print(f"📈 Sistemdeki Toplam Kazanılan AKTS : {genel_akts}")
        print(f"🏆 Ağırlıklı Genel Not Ortalaması (GPA) : {gpa:.2f} / 100")
        print(f"======================================================================")

    except Exception as e:
        print(f"❌ Transkript raporu oluşturulurken hata: {e}")


# =======================================================================
# [Rapor 4.3] Bölüm Müfredat Programı Raporu
# =======================================================================
def bolum_mufredat_raporu(conn):
    print("\n--- BÖLÜM MÜFREDAT PROGRAMI RAPORU ---")
    bolum_adi = input("Mufredatini gormek istediginiz Bolum Adini giriniz (Orn: Bilgisayar Muhendisligi): ").strip()
    
    try:
        with conn.cursor() as cur:
            sorgu = """
                SELECT 
                    d.ders_kodu, 
                    d.ders_adi, 
                    d.mufredat_sinif, 
                    d.yariyil, 
                    d.ders_turu, 
                    d.akts, 
                    d.teorik_saat, 
                    d.uygulama_saat,
                    COALESCE(STRING_AGG(o.onkosul_ders_kodu, ', '), '-') as onkosullar
                FROM ders d
                LEFT JOIN ders_onkosul o ON d.ders_kodu = o.ders_kodu
                WHERE LOWER(d.acan_bolum) = LOWER(%s)
                GROUP BY 
                    d.ders_kodu, d.ders_adi, d.mufredat_sinif, d.yariyil, 
                    d.ders_turu, d.akts, d.teorik_saat, d.uygulama_saat
                ORDER BY 
                    d.mufredat_sinif ASC,                     
                    d.yariyil ASC,                            
                    CASE WHEN d.ders_turu = 'Zorunlu' THEN 1  
                         WHEN d.ders_turu = 'Secmeli' THEN 2 
                         ELSE 3 END,
                    d.ders_kodu ASC;                          
            """
            cur.execute(sorgu, (bolum_adi,))
            ham_veriler = cur.fetchall()
            
        if not ham_veriler:
            print("Uyari: Bu bolume ait herhangi bir mufredat dersi bulunamadi.")
            return

        print(f"\n--- {bolum_adi.upper()} Resmi Mufredat Programi ---")
        print("=" * 110)
        baslik = f"{'Kod':<8} | {'Ders Adi':<30} | {'Sinif':<5} | {'Yariyil':<7} | {'Tur':<8} | {'AKTS':<4} | {'T+U':<5} | {'Onkosul'}"
        print(baslik)
        print("-" * 110)
        
        for satir in ham_veriler:
            d = tuple(satir)
            yariyil_str = "Guz" if int(d[3]) == 1 else "Bahar"
            ders_saati = f"{d[6]}+{d[7]}"
            
            # Veritabanından gelen metinlerdeki Türkçe karakterleri terminal çökmesin diye temizliyoruz
            ders_adi_temiz = str(d[1]).replace('ı','i').replace('ş','s').replace('ğ','g').replace('ç','c').replace('ö','o').replace('ü','u').replace('İ','I').replace('Ş','S').replace('Ğ','G').replace('Ç','C').replace('Ö','O').replace('Ü','U')
            ders_turu_temiz = str(d[4]).replace('ı','i').replace('ş','s').replace('ğ','g').replace('ç','c').replace('ö','o').replace('ü','u').replace('İ','I').replace('Ş','S').replace('Ğ','G').replace('Ç','C').replace('Ö','O').replace('Ü','U')
            onkosul_temiz = str(d[8]).replace('ı','i').replace('ş','s').replace('ğ','g').replace('ç','c').replace('ö','o').replace('ü','u').replace('İ','I').replace('Ş','S').replace('Ğ','G').replace('Ç','C').replace('Ö','O').replace('Ü','U')
            
            print(f"{str(d[0]):<8} | {ders_adi_temiz:<30} | {str(d[2]):<5} | {yariyil_str:<7} | {ders_turu_temiz:<8} | {str(d[5]):<4} | {ders_saati:<5} | {onkosul_temiz}")
            
        print("=" * 110)
        
    except Exception as e:
        print(f"Hata: Mufredat raporu olusturulurken hata meydana geldi: {e}")


# =======================================================================
# [Rapor 4.4] Önkoşul Zinciri Analizi Raporu
# =======================================================================
def onkosul_zinciri_raporu(conn):
    print("\n--- ONKOSUL ZINCIRI ANALIZI RAPORU ---")
    hedef_ders = input("Onkosul zincirini analiz etmek istediginiz Ders Kodunu giriniz (Orn: BIL202): ").strip().upper()
    
    try:
        with conn.cursor() as cur:
            # Sorgudaki tüm 'onkosul' tablo isimleri senin veri tabanındaki 'ders_onkosul' ismiyle değiştirildi.
            sorgu = """
                WITH RECURSIVE onkosul_zinciri AS (
                    SELECT 
                        o.onkosul_ders_kodu, 
                        d.ders_adi, 
                        1 AS derinlik
                    FROM ders_onkosul o
                    INNER JOIN ders d ON o.onkosul_ders_kodu = d.ders_kodu
                    WHERE o.ders_kodu = %s
                    
                    UNION
                    
                    SELECT 
                        o_ileri.onkosul_ders_kodu, 
                        d_ileri.ders_adi, 
                        oz.derinlik + 1 AS derinlik
                    FROM ders_onkosul o_ileri
                    INNER JOIN onkosul_zinciri oz ON o_ileri.ders_kodu = oz.onkosul_ders_kodu
                    INNER JOIN ders d_ileri ON o_ileri.onkosul_ders_kodu = d_ileri.ders_kodu
                )
                SELECT DISTINCT onkosul_ders_kodu, ders_adi, derinlik
                FROM onkosul_zinciri
                ORDER BY derinlik ASC, onkosul_ders_kodu ASC;
            """
            cur.execute(sorgu, (hedef_ders,))
            ham_veriler = cur.fetchall()
            
        if not ham_veriler:
            print(f"Info: {hedef_ders} dersinin herhangi bir onkosul zinciri bulunmamaktadir (Dogrudan alinabilir).")
            return

        print(f"\n--- {hedef_ders} Dersi Icin Tam Onkosul Zincir Analizi ---")
        print("=" * 65)
        print(f"{'Derinlik':<10} | {'Ders Kodu':<10} | {'Ders Adi'}")
        print("-" * 65)
        
        for satir in ham_veriler:
            z = tuple(satir)
            
            # Türkçe karakter temizliği
            ders_adi_temiz = str(z[1]).replace('ı','i').replace('ş','s').replace('ğ','g').replace('ç','c').replace('ö','o').replace('ü','u').replace('İ','I').replace('Ş','S').replace('Ğ','G').replace('Ç','C').replace('Ö','O').replace('Ü','U')
            
            derinlik_str = f"{z[2]}. Derece"
            print(f"{derinlik_str:<10} | {str(z[0]):<10} | {ders_adi_temiz}")
            
        print("=" * 65)
        
    except Exception as e:
        print(f"Hata: Onkosul zinciri hesaplanirken hata olustu: {e}")

# =======================================================================
# ANA PROGRAM DÖNGÜSÜ (Menü Sistemi)
# =======================================================================
def ana_menu():
    conn = veritabani_baglantisi_kur()
    if not conn:
        print("❌ Veri tabanına bağlanılamadığı için uygulama başlatılamıyor!")
        return

    print("🚀 ÜDKS Sistemine Hoş Geldiniz!")
    
    while True:
        print("\n========================================")
        print("        📚 ÜDKS YÖNETİM MENÜSÜ         ")
        print("========================================")
        print("[1] Yeni Öğrenci Ekle (Create)")
        print("[2] Yeni Ders Ekle (Create)")
        print("[3] Öğrenci Derse Kayıt Et (Create/Update)")
        print("[4] Öğrenci Ders Kaydı Sil (Delete)")
        print("[5] Tüm Öğrencileri Listele (Read)")
        print("----------------------------------------")
        print("      📊 BÖLÜM 4: RAPORLAR VE ANALİZ     ")
        print("----------------------------------------")
        print("[6] Sınıf Listesi Raporu (4.1)")
        print("[7] Öğrenci Transkript Raporu (4.2)")
        print("[8] Bölüm Müfredat Programı Raporu (4.3)")
        print("[9] Önkoşul Zinciri Analizi Raporu (4.4)")
        print("[0] Güvenli Çıkış")
        print("========================================")
        
        secim = input("Lütfen yapmak istediğiniz işlemi seçin: ").strip()
        
        if secim == "1":
            ogrenci_ekle(conn)
        elif secim == "2":
            ders_ekle(conn)
        elif secim == "3":
            ogrenci_derse_kaydet(conn)
        elif secim == "4":
            ogrenci_ders_kaydi_sil(conn)
        elif secim == "5":
            tum_ogrencileri_listele(conn)
        elif secim == "6":
            sinif_listesi_raporu(conn)
        elif secim == "7":
            ogrenci_transkripti_raporu(conn)
        elif secim == "8":
            bolum_mufredat_raporu(conn)
        elif secim == "9":
            onkosul_zinciri_raporu(conn)
        elif secim == "0":
            print("\n🔒 Veri tabanı bağlantısı güvenli bir şekilde kapatılıyor...")
            conn.close()
            print("👋 Uygulamadan çıkış yapıldı. İyi günler!")
            break
        else:
            print("❌ Geçersiz seçim! Lütfen menüdeki rakamlardan birini giriniz.")

if __name__ == "__main__":
    ana_menu()
