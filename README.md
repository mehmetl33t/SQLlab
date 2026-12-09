# SiberBank — Uygulamalı SQL Injection Eğitim Laboratuvarı (SQLlab)

Bu proje, web güvenliğine giriş seviyesinde **tarayıcı geliştirici araçlarını (`F12`)** ve **SQL Injection** temellerini gerçekçi bir dijital bankacılık web uygulaması (**SiberBank**) üzerinde deneyimlemek amacıyla hazırlanmıştır.

> **Hızlı İndirme (Git Bilmeyenler İçin):** Doğrudan hazır arşiv paketini indirmek için **[SQLlab.zip Paketi İndir](https://github.com/mehmetl33t/SQLlab/releases/latest/download/SQLlab.zip)** bağlantısına tıklayabilir veya sağ üstteki yeşil **`<> Code` → `Download ZIP`** düğmesini kullanabilirsiniz.

---

## Bilgisayarınıza Kurulum ve Çalıştırma

Laboratuvarı kendi bilgisayarınızda **Python** ile doğrudan (hiçbir veritabanı sunucusu kurmadan) veya isterseniz **Docker** ile çalıştırabilirsiniz.

### Yöntem 1: Python ile Hızlı Çalıştırma (Önerilen)

Bilgisayarınızda **Python 3.10 veya üzeri** kurulu olması yeterlidir. Kurulu değilse [python.org/downloads](https://www.python.org/downloads/) adresinden indirip kurabilirsiniz *(Windows kurulum ekranında en alttaki **"Add Python to PATH"** kutucuğunu işaretlemeyi unutmayın)*.

#### A) Windows'ta Tek Tıkla Başlatma
1. İndirdiğiniz klasörü arşivden (RAR / ZIP) masaüstüne çıkarın.
2. Klasörün içindeki **`baslat_windows.bat`** dosyasına çift tıklayın.
3. Açılan siyah komut penceresinde yazan adresi (örneğin `http://127.0.0.1:8080` veya `http://127.0.0.1:5055`) kopyalayıp tarayıcınızda açın!

#### B) Terminal / Komut İstemi ile Başlatma (Windows, macOS, Linux)

Terminali (veya PowerShell / CMD) açıp proje klasörünün içine girin ve şu komutları sırasıyla çalıştırın:

```bash
# 1. Gerekli kütüphaneyi yükleyin
pip install -r requirements.txt

# 2. Laboratuvarı başlatın
python run.py
```

*(macOS veya Linux kullanıyorsanız `pip3` ve `python3 run.py` komutlarını veya `bash baslat_mac_linux.sh` betiğini kullanabilirsiniz.)*

Terminalde **`[+] SiberBank hazir! Tarayicinizdan su adrese gidin: http://127.0.0.1:8080`** (veya `8080` portu bilgisayarınızda doluysa `http://127.0.0.1:5055`) mesajını gördüğünüzde bu adresi Chrome, Edge veya Firefox tarayıcınızda açın.

---

### Yöntem 2: Docker ile Çalıştırma (İsteğe Bağlı — MySQL 8.0 Ortamı)

Bilgisayarınızda **Docker Desktop** kuruluysa projeyi tek komutla MySQL 8.0 konteyneriyle birlikte ayağa kaldırabilirsiniz:

```bash
docker compose up -d --build
```

Ardından tarayıcınızdan **`http://127.0.0.1:8080`** adresine gidin. Kapatmak istediğinizde `docker compose down` komutunu çalıştırabilirsiniz.

---

## Laboratuvar Nasıl Çözülür?

1. Tarayıcınızda **SiberBank** ana sayfası açıldığında sağ alt köşedeki **`Görev & İpuçları (0/3)`** düğmesine tıklayın.
2. Burada tamamlamanız gereken **3 gerçekçi sızma testi görevi** yer almaktadır.
3. Bir görevde takılırsanız hemen altındaki **`İpucu 1'i Göster`**, **`İpucu 2'yi Göster`** ve **`İpucu 3'ü Göster`** başlıklarına tıklayarak adım adım yardım alabilirsiniz.
4. Önemli hatırlatma: SQL ifadeleri F12'nin `Console` sekmesine **değil**, doğrudan web sayfasının üzerindeki **giriş / dekont / arama kutularının içine** yazılır (`F12 -> Elements` sekmesi sayfanın HTML kodunu incelemek ve form kısıtlamalarını düzenlemek için kullanılır).
5. Her görevde ulaştığınız bulguyu sağ alttaki kutunun **Doğrula** bölümüne girerek `3/3` ilerlemeyi tamamlayın!

---

## Sık Sorulan Sorular & Sıfırlama

- **"`python` veya `pip` tanınmıyor" hatası alıyorum:**
  Windows'ta `python` yerine `py` komutunu deneyin:
  ```powershell
  py -m pip install flask
  py run.py
  ```
- **Veritabanını ve görev ilerlemesini ilk haline nasıl sıfırlarım?**
  - Python ile çalıştırıyorsanız terminalde `Ctrl + C` ile sunucuyu durdurun, klasörde oluşan `siberbank_local.sqlite3` dosyasını silin ve tekrar `python run.py` çalıştırın.
  - Docker ile çalıştırıyorsanız `docker compose down -v && docker compose up -d` komutunu çalıştırın.
- **Güvenli (Yamalı) Modu Deneme:**
  Zafiyetlerin güvenli kodlama (`Prepared Statement`) ile nasıl engellendiğini görmek isterseniz `.env.example` dosyasını `.env` adıyla kopyalayıp içindeki `SECURE_MODE=true` değerini aktif ederek sunucuyu yeniden başlatabilirsiniz.

---

> **Yasal Uyarı:** Bu yazılım yalnızca siber güvenlik eğitimi ve güvenli kodlama farkındalığı amacıyla yerel ortamda çalıştırılmak üzere geliştirilmiştir. İçerdiği tüm kurum, kişi, hesap ve işlem bilgileri tamamen kurgusaldır.
