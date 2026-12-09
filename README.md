# SiberBank SQL Injection Lab

Web güvenliğine yeni başlayanlar için hazırladığımız bu laboratuvarda, SiberBank adlı kurgusal bir dijital bankacılık sitesi üzerinde temel SQL Injection mantığını ve tarayıcı geliştirici araçlarını (`F12`) uygulamalı olarak deneyeceksiniz.

Git kullanmıyorsanız hazır paketi doğrudan [SQLlab.zip olarak buradan indirebilirsiniz](https://github.com/mehmetl33t/SQLlab/releases/latest/download/SQLlab.zip).

## Kurulum ve Çalıştırma

Bilgisayarınızda Python 3 kurulu olması yeterlidir. Kurulu değilse [python.org](https://www.python.org/downloads/) adresinden indirirken kurulum ekranındaki **Add Python to PATH** kutucuğunu işaretlemeyi unutmayın.

Windows kullanıyorsanız arşivi klasöre çıkardıktan sonra içindeki `baslat_windows.bat` dosyasına çift tıklayarak uygulamayı doğrudan başlatabilirsiniz.

Terminal üzerinden çalıştırmak isterseniz proje klasöründe şu iki komutu girin:

```bash
pip install -r requirements.txt
python run.py
```

Sunucu ayağa kalktığında terminalde yazan adresi (`http://127.0.0.1:8080` veya `http://127.0.0.1:5055`) tarayıcınızda açın. Docker kullanmak isterseniz `docker compose up -d --build` komutuyla da aynı ortamı başlatabilirsiniz.

## Nasıl İlerleyeceksiniz?

Site açıldığında sağ alt köşedeki **Görev & İpuçları** butonuna tıklayarak 3 aşamalı görev listesine ulaşabilirsiniz. Takıldığınız noktalarda her görevin altındaki ipuçlarını sırayla açabilir, bulduğunuz sonuçları aynı pencereden kontrol edebilirsiniz. SQL ifadelerini F12 konsoluna değil, doğrudan sayfadaki giriş ve arama kutularına yazmanız gerekir.

Çalışmayı baştan almak isterseniz sunucuyu kapatıp klasörde oluşan `siberbank_local.sqlite3` dosyasını silmeniz yeterlidir.

Bu proje yalnızca siber güvenlik eğitimi için hazırlanmıştır; sitedeki tüm kişi ve hesap bilgileri kurgusaldır.
