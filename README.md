# SiberBank SQL Injection Lab

Web güvenliğine yeni başlayanlar için hazırladığımız bu laboratuvarda, SiberBank adlı kurgusal bir dijital bankacılık sitesi üzerinde temel SQL Injection mantığını ve tarayıcı geliştirici araçlarını (`F12`) uygulamalı olarak deneyeceksiniz.

Git kullanmıyorsanız hazır paketi doğrudan [buradan ZIP olarak indirebilirsiniz](https://github.com/mehmetl33t/SQLlab/releases/latest/download/SQLlab.zip).

## Kurulum ve Çalıştırma

Bilgisayarınızda Python, veritabanı veya ek bir kurulum gerekmez; yalnızca **Docker** yüklü olması yeterlidir. Başlatıcı, Docker kapalıysa otomatik olarak açar, laboratuvarı başlatır ve tarayıcınızı açar.

1. İndirdiğiniz ZIP arşivini bir klasöre çıkartın.
2. **Windows:** `baslat_windows.bat` dosyasına çift tıklayın.
3. **Linux / macOS:** Klasörde terminal açıp tek komutla başlatın:

```bash
./baslat_mac_linux.sh
```

> İzin hatası alırsanız `bash baslat_mac_linux.sh` veya doğrudan `docker compose up -d --build` komutunu kullanabilirsiniz.

Hazır olduğunda tarayıcınız otomatik olarak `http://localhost:8080` adresinde açılır.

Laboratuvarı durdurmak için:

```bash
docker compose down
```

Çalışmayı tamamen sıfırlamak için:

```bash
docker compose down && docker compose up -d --build
```

## Nasıl İlerleyeceksiniz?

Site açıldığında sağ alt köşedeki **Görev & İpuçları** butonuna tıklayarak 3 aşamalı görev listesine ulaşabilirsiniz. Takıldığınız noktalarda her görevin altındaki ipuçlarını sırayla açabilir, bulduğunuz sonuçları aynı pencereden kontrol edebilirsiniz. SQL ifadelerini F12 konsoluna değil, doğrudan sayfadaki giriş ve arama kutularına yazmanız gerekir.

Bu proje yalnızca siber güvenlik eğitimi için hazırlanmıştır; sitedeki tüm kişi ve hesap bilgileri kurgusaldır.
