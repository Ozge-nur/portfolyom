import json
import os
import uuid
import random
from datetime import datetime

# Verilerin kaydedileceği JSON dosyası
DATA_FILE = "data.json"

# Yapay zeka tavsiyeleri için kullanılacak örnek veritabanı
AI_DATABASE = [
    {"title": "Dune", "type": "book", "reason": "Bilim kurgu başyapıtlarını seviyorsunuz gibi görünüyor.", "desc": "Frank Herbert'in epik bilim kurgu şaheseri."},
    {"title": "Interstellar", "type": "movie", "reason": "Derin uzay ve zaman temaları tam size göre.", "desc": "Christopher Nolan tarafından yönetilen bir görsel şölen."},
    {"title": "Körlük", "type": "book", "reason": "Distopik ve psikolojik türde ilgilerinize dayanarak.", "desc": "José Saramago'nun sarsıcı bir eseri."},
    {"title": "Parazit", "type": "movie", "reason": "Hikaye anlatımına önem veriyor olmanıza istinaden.", "desc": "Bong Joon Ho'nun Oscar ödüllü başyapıtı."},
    {"title": "Suç ve Ceza", "type": "book", "reason": "Klasikleri ve derin karakter analizlerini seviyorsunuz.", "desc": "Dostoyevski'nin unutulmaz romanı."},
    {"title": "Matrix", "type": "movie", "reason": "Aksiyon dolu zeki filmlere olan ilginizden.", "desc": "Wachowski kardeşlerin gişe rekorları kıran serisi."},
    {"title": "Vakıf", "type": "book", "reason": "Geniş evrenli bilim kurgu serilerini sevdiğiniz için.", "desc": "Isaac Asimov'un ünlü bilim kurgu serisi."},
    {"title": "Yıldız Savaşları", "type": "movie", "reason": "Epik bilim kurgu maceralarını beğenebilirsiniz.", "desc": "George Lucas'ın kült serisi."}
]

def verileri_yukle():
    """
    JSON dosyasından kullanıcı verilerini okur ve listeye çevirir.
    Dosya yoksa veya okuma sırasında hata olursa boş bir liste döndürür.
    """
    # Dosya sisteminde mevcut mu kontrol et
    if not os.path.exists(DATA_FILE):
        return []
    try:
        # JSON dosyasını utf-8 formatında aç ve oku
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        # Hata durumunda (bozuk dosya vb.) boş liste dön
        return []

def verileri_kaydet(veriler):
    """
    Kullanıcının kitap ve film listesini JSON dosyasına kaydeder.
    """
    # Dosyayı yazma modunda aç, verileri listeyi bozmadan JSON olarak kaydet
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(veriler, f, ensure_ascii=False, indent=4)

def ekran_temizle():
    """
    Terminal ekranını temizler.
    Windows için 'cls', macOS/Linux için 'clear' komutunu çalıştırır.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

def durum_cevir(durum_kodu):
    """
    Durum kodlarını Türkçe açıklamalara dönüştürür.
    Arayüzde daha okunaklı görünmesi için kullanılır.
    """
    durumlar = {
        "todo": "Yapılacaklar",
        "inprogress": "Devam Ediyor",
        "completed": "Tamamlandı"
    }
    return durumlar.get(durum_kodu, durum_kodu)

def tur_cevir(tur_kodu):
    """
    Tür kodlarını Türkçe açıklamalara dönüştürür.
    Arayüzde İngilizce tiplerin Türkçe karşılığını basmak için.
    """
    turler = {
        "book": "Kitap",
        "movie": "Film"
    }
    return turler.get(tur_kodu, tur_kodu)

def yeni_eser_ekle(veriler):
    """
    Kullanıcıdan eserle ilgili bilgileri alarak listeye ekler.
    Alınan detaylar: Başlık, Kategori, Durum, Puan ve Notlar.
    Eklenen eser aynı anda JSON dosyasına kaydedilir.
    """
    ekran_temizle()
    print("--- YENİ ESER EKLE ---")
    
    # Başlık girişini zorunlu kılıyoruz
    baslik = input("Eser Adı: ").strip()
    if not baslik:
        print("Eser adı boş olamaz!")
        input("\nDevam etmek için Enter'a basın...")
        return

    # Kategori seçimi (Kitap veya Film)
    print("\nKategori Seçin:")
    print("1. Kitap")
    print("2. Film")
    tur_secim = input("Seçiminiz (1/2): ")
    eser_turu = "book" if tur_secim == "1" else "movie"

    # Durum (Yapılacaklar, Devam Ediyor, Tamamlandı)
    print("\nDurum Seçin:")
    print("1. Yapılacaklar (Daha başlanmadı)")
    print("2. Devam Ediyor (Şu an okuyorum/izliyorum)")
    print("3. Tamamlandı (Okudum/İzledim)")
    durum_secim = input("Seçiminiz (1/2/3): ")
    
    durumlar = {"1": "todo", "2": "inprogress", "3": "completed"}
    durum = durumlar.get(durum_secim, "todo")

    # Tamamlanmış öğeler için kullanıcıdan rating (Puan) talep ediyoruz
    puan = None
    if durum == "completed":
        while True:
            try:
                puan_girdi = int(input("\nPuanınız (1-5): "))
                if 1 <= puan_girdi <= 5:
                    puan = puan_girdi
                    break
                else:
                    print("Lütfen 1 ile 5 arasında bir sayı girin.")
            except ValueError:
                print("Lütfen geçerli bir sayı girin.")
    
    # İsteğe bağlı not ekleme bölümü
    notlar = input("\nKişisel Notlarınız (İsteğe bağlı): ").strip()

    # Yeni eseri bir sözlük (dictionary) olarak yapılandırıyoruz
    yeni_eser = {
        "id": str(uuid.uuid4())[:8], # Benzersiz kısa bir kimlik veriyoruz
        "title": baslik,
        "type": eser_turu,
        "status": durum,
        "notes": notlar,
        "rating": puan,
        "dateAdded": datetime.now().isoformat() # Eklenme tarihi
    }

    # Ana listeye ekliyor ve diske(JSON) yazıyoruz
    veriler.append(yeni_eser)
    verileri_kaydet(veriler)
    print(f"\n'{baslik}' başarıyla eklendi!")
    input("\nDevam etmek için Enter'a basın...")

def eserleri_listele(veriler):
    """
    Tüm eserleri, sadece kitapları veya sadece filmleri panolar halinde listeler.
    Eserleri (Yapılacaklar, Devam Edenler, Tamamlananlar) sütunlarına uygun gruplar.
    """
    ekran_temizle()
    print("--- ESERLERİ LİSTELE ---")
    print("1. Tüm Eserler")
    print("2. Sadece Kitaplar")
    print("3. Sadece Filmler")
    
    filtre_secim = input("Filtre Seçimi (1/2/3): ")
    
    # Kullanıcı seçimine göre filtreliyoruz
    gosterilecekler = veriler
    if filtre_secim == "2":
        gosterilecekler = [v for v in veriler if v["type"] == "book"]
    elif filtre_secim == "3":
        gosterilecekler = [v for v in veriler if v["type"] == "movie"]

    # Çıktıları kategorize edecek durum grupları
    durum_gruplari = {"todo": [], "inprogress": [], "completed": []}
    for eser in gosterilecekler:
        durum_gruplari[eser["status"]].append(eser)

    ekran_temizle()
    print("================ KÜLTÜR İZİ PANOSU ================\n")
    
    # 3 farlı pano kategorisi üzerinden dönüp listeleri ekrana basıyoruz
    for durum_kodu, durum_adi in [("todo", "YAPILACAKLAR"), ("inprogress", "DEVAM EDENLER"), ("completed", "TAMAMLANANLAR")]:
        liste = durum_gruplari[durum_kodu]
        print(f"[{durum_adi}] ({len(liste)} Eser)")
        print("-" * 40)
        
        # Eğer bu kategoride hiç eser yoksa bilgi mesajı
        if not liste:
            print("  Henüz eser yok.\n")
        
        # Eser bilgileri ekrana yazdırılıyor
        for eser in liste:
            puan_metni = f" | Puan: {eser['rating']}/5" if eser.get("rating") else ""
            not_metni = f"\n    Not: {eser['notes']}" if eser.get("notes") else ""
            print(f"  ID: {eser['id']} | {eser['title']} ({tur_cevir(eser['type'])}){puan_metni}{not_metni}")
        print("\n")

    input("Ana menüye dönmek için Enter'a basın...")

def eser_duzenle(veriler):
    """
    Belirli bir ID alanındaki eserin bilgilerini, durumunu veya notlarını düzenler.
    Kullanıcı mevcut değerleri aynen bırakmak istiyorsa entar'a basarak es geçebilir.
    """
    ekran_temizle()
    print("--- ESER DÜZENLE ---")
    eser_id = input("Düzenlemek istediğiniz eserin ID'sini girin: ").strip()
    
    # Parametre olarak gelen ID ile örtüşen eseri bulur (yoksa None)
    hedef_eser = next((e for e in veriler if e["id"] == eser_id), None)
    
    if not hedef_eser:
        print("Bu ID'ye sahip bir eser bulunamadı.")
        input("\nDevam etmek için Enter'a basın...")
        return

    # Başlık Düzenleme
    print(f"\nŞu anki başlık: {hedef_eser['title']}")
    yeni_baslik = input("Yeni başlık (değiştirmemek için boş bırakın): ").strip()
    if yeni_baslik:
        hedef_eser["title"] = yeni_baslik

    # Durum Düzenleme
    print(f"\nŞu anki durum: {durum_cevir(hedef_eser['status'])}")
    print("1. Yapılacaklar  2. Devam Ediyor  3. Tamamlandı")
    yeni_durum_girdi = input("Yeni durum seçin (değiştirmemek için boş bırakın): ").strip()
    
    durumlar = {"1": "todo", "2": "inprogress", "3": "completed"}
    if yeni_durum_girdi in durumlar:
        hedef_eser["status"] = durumlar[yeni_durum_girdi]
        
        # Eğer eser sonradan tamamlandıysa kullanıcıdan puan alalım
        if hedef_eser["status"] == "completed":
            while True:
                try:
                    puan_girdi = int(input("\nPuanınız (1-5): "))
                    if 1 <= puan_girdi <= 5:
                        hedef_eser["rating"] = puan_girdi
                        break
                    else:
                        print("Lütfen 1 ile 5 arasında bir sayı girin.")
                except ValueError:
                    print("Lütfen geçerli bir sayı girin.")
        else:
            hedef_eser["rating"] = None # Diğer durumlara geçirirse puan silinir

    # Not Düzenleme
    print(f"\nŞu anki not: {hedef_eser.get('notes', '')}")
    yeni_not = input("Yeni not (değiştirmemek için boş bırakın): ").strip()
    if yeni_not:
        hedef_eser["notes"] = yeni_not

    # Güncellenmiş listeyi JSON dosyasına yazıyoruz
    verileri_kaydet(veriler)
    print("\nEser başarıyla güncellendi!")
    input("\nDevam etmek için Enter'a basın...")

def eser_sil(veriler):
    """
    ID'si alınan eseri genel diziden kaldırır ve JSON dosyasına kaydeder.
    """
    ekran_temizle()
    print("--- ESER SİL ---")
    eser_id = input("Silmek istediğiniz eserin ID'sini girin: ").strip()
    
    baslangic_sayisi = len(veriler)
    
    # ID eşleşmeyenleri filtreleyerek ana listeyi güncelliyoruz
    veriler[:] = [e for e in veriler if e["id"] != eser_id]
    
    # Eğer listede bir kısalma varsa silme başaralıdır
    if len(veriler) < baslangic_sayisi:
        verileri_kaydet(veriler)
        print("\nEser başarıyla silindi.")
    else:
        print("\nBu ID'ye sahip bir eser bulunamadı.")
        
    input("\nDevam etmek için Enter'a basın...")

def arama_yap(veriler):
    """
    Kullanıcının yazdığı kelimeyi tüm listelerin Başlık ve Notlarında arar.
    Sonuç olarak bulunan eserlerin temel id ve detaylarını verir.
    """
    ekran_temizle()
    print("--- ARAMA ---")
    kelime = input("Aranacak kelimeyi girin: ").strip().lower()
    
    sonuclar = []
    # Tüm liste üzerinde basit ve esnek bir arama iterasyonu
    for eser in veriler:
        if kelime in eser["title"].lower() or (eser.get("notes") and kelime in eser["notes"].lower()):
            sonuclar.append(eser)
            
    print(f"\nBulunan sonuç sayısı: {len(sonuclar)}\n")
    for eser in sonuclar:
        print(f"[{eser['id']}] {eser['title']} ({tur_cevir(eser['type'])}) - {durum_cevir(eser['status'])}")
        
    input("\nAna menüye dönmek için Enter'a basın...")

def yapay_zeka_onerileri(veriler):
    """
    Tıpkı web sürümünde olduğu gibi kullanıcının bitirdiği ve yüksek (>=4) puan verdiği
    Kitap/Film sayı oranlarına bakarak, basit bir algoritma ile gömülü veri tabanından
    kullanıcıya kişiselleştirilmiş 3-4 eser tavsiye eder.
    Tavsiyeler listeye kolayca "Yapılacaklar" durumuyla dahil edilebilir.
    """
    ekran_temizle()
    print("--- YAPAY ZEKA ÖNERİLERİ ---\n")
    
    begeni_limiti = 4
    # Beğenilenlerin sayısını ölç
    begenilen_filmler = [e for e in veriler if e["type"] == "movie" and e["status"] == "completed" and (e.get("rating") or 0) >= begeni_limiti]
    begenilen_kitaplar = [e for e in veriler if e["type"] == "book" and e["status"] == "completed" and (e.get("rating") or 0) >= begeni_limiti]
    
    # Kullanıcının veri dosyasında olan şeyleri tekrar önermemek için engelliyoruz
    mevcut_basliklar = [e["title"].lower() for e in veriler]
    uygun_adaylar = [a for a in AI_DATABASE if a["title"].lower() not in mevcut_basliklar]
    
    if not uygun_adaylar:
        print("Sistemde şu an size önerebileceğimiz yeni bir eser kalmadı.")
        input("\nDevam etmek için Enter'a basın...")
        return
        
    oneriler = []
    
    film_puani = len(begenilen_filmler)
    kitap_puani = len(begenilen_kitaplar)
    
    # Eğer filmler kitaplardan daha baskınsa film öncelikli listele
    if film_puani > kitap_puani:
        oneriler = [a for a in uygun_adaylar if a["type"] == "movie"][:3]
        kitap_adayi = next((a for a in uygun_adaylar if a["type"] == "book"), None)
        if kitap_adayi:
            oneriler.append(kitap_adayi)
            
    # Eğer kitaplar filmlerden daha baskınsa kitap öncelikli listele
    elif kitap_puani > film_puani:
        oneriler = [a for a in uygun_adaylar if a["type"] == "book"][:3]
        film_adayi = next((a for a in uygun_adaylar if a["type"] == "movie"), None)
        if film_adayi:
            oneriler.append(film_adayi)
            
    # İki medyanın da oranı aynıysa rastgele harmanla ve öner (max 4 adet)
    else:
        kura = min(4, len(uygun_adaylar))
        oneriler = random.sample(uygun_adaylar, kura)
        
    print("Yapay Zeka izleme ve okuma geçmişinizi analiz etti ve şunları buldu:\n")
    
    # Önerilen eserleri nedenleriyle birlikte ekrana bas
    for idx, oneri in enumerate(oneriler, 1):
        print(f"{idx}. {oneri['title']} ({tur_cevir(oneri['type'])})")
        print(f"   Neden Önerildi: {oneri['reason']}")
        print(f"   Açıklama: {oneri['desc']}\n")
        
    secim = input("Listeye eklemek istediğiniz tavsiyenin numarasını girin (veya iptal için boş bırakın): ").strip()
    
    # Seçim numara ise ve yelpaze içindeyse işleve koy
    if secim and secim.isdigit():
        indeks = int(secim) - 1
        if 0 <= indeks < len(oneriler):
            secilen = oneriler[indeks]
            yeni_eser = {
                "id": str(uuid.uuid4())[:8],
                "title": secilen["title"],
                "type": secilen["type"],
                "status": "todo",
                "notes": "Yapay zeka önerisi.",
                "rating": None,
                "dateAdded": datetime.now().isoformat()
            }
            # Listeye atıp JSON dosyasını da güncelliyoruz
            veriler.append(yeni_eser)
            verileri_kaydet(veriler)
            print(f"\n'{secilen['title']}' listenize başarıyla (Yapılacaklar) olarak eklendi!")
    
    input("\nDevam etmek için Enter'a basın...")

def main():
    """
    Ana program döngüsü. Menüyü gösterir ve kullanıcı seçimlerini işleyerek uygulamanın yaşam döngüsünü kontrol eder.
    Program çalıştırıldığında ilk burası çağrılır.
    """
    # Uygulama başlarken JSON sistemindeki kalıcı verileri RAM'a çeker
    veriler = verileri_yukle()
    
    while True:
        ekran_temizle()
        print("================ KÜLTÜR İZİ ================")
        print("          Kitap ve Film Takip Arayüzü")
        print("============================================")
        print("Toplam Eser: ", len(veriler))
        print("--------------------------------------------")
        print("1. Yeni Eser Ekle")
        print("2. Eserleri Listele / Panoyu Görüntüle")
        print("3. Eser Düzenle")
        print("4. Eser Sil")
        print("5. Eserlerde Arama Yap")
        print("6. Yapay Zeka Önerileri")
        print("7. Çıkış")
        print("============================================")
        
        secim = input("Lütfen işleminizi seçin (1-7): ").strip()
        
        if secim == "1":
            yeni_eser_ekle(veriler)
        elif secim == "2":
            eserleri_listele(veriler)
        elif secim == "3":
            eser_duzenle(veriler)
        elif secim == "4":
            eser_sil(veriler)
        elif secim == "5":
            arama_yap(veriler)
        elif secim == "6":
            yapay_zeka_onerileri(veriler)
        elif secim == "7":
            print("\nKültür İzi uygulamasını kullandığınız için teşekkürler. Güle güle!")
            break
        else:
            print("\nGeçersiz seçim. Lütfen tekrar deneyin.")
            input("Devam etmek için Enter'a basın...")

# Program tetikleyici noktası
if __name__ == "__main__":
    main()
