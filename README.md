# Uzaylılar Çay Bahçesinde

Programlama Lab-I Proje 2 için Python 3 ve UPBGE 0.50 ile hazırlanan, dosya tabanlı bir kule savunma oyunu.

## Proje yapısı

- `kurallar.py`: UPBGE'den bağımsız oyun kuralları, dosya doğrulama, tick simülasyonu ve JSON/CSV çıktısı.
- `oyun.blend`, `oyun_bge.py`: 2.5D piksel sanatlı UPBGE sahnesi ve gerçek zamanlı oyun arayüzü.
- `create_scene.py`: `oyun.blend` sahnesini UPBGE 0.50 ile yeniden oluşturma betiği.
- `deneme_verileri/`: Beş örnek seviye.
- `paket_ornek/`, `test_calistir.py`: Verilen test paketi ve test çalıştırıcısı.
- `tests/`: Kurallar için odaklı ek testler.

## Kurallar modülü

UPBGE kurulumu gerektirmeden çalıştırılabilir. Hızlı doğrulama için `TestEt.bat` dosyasına çift tıklayın; betik Python dosyalarını derler, verilen test paketini, ek birim testlerini ve beş demo seviyesini çalıştırır.

```powershell
.\TestEt.bat
python .\test_calistir.py .\paket_ornek
python -m unittest discover -s tests -v
python .\test_demos.py
python .\kurallar.py .\deneme_verileri\veri_1 .\sonuc.json
```

Komut satırı çalıştırması `sonuc.json` ve `log.csv` oluşturur. Sonuç dosyası ve log yolu değiştirilebilir:

```powershell
python .\kurallar.py .\deneme_verileri\veri_1 .\sonuc.json --log .\log.csv
```

## Oyunu çalıştırma

Proje klasöründeki `Baslat.bat` dosyasına çift tıklayın. UPBGE 0.50 bulunamazsa başlatıcı, resmi Windows paketini (yaklaşık 280 MB) indirip SHA-256 ile doğrular, gerekli 7-Zip çıkarıcısını indirir ve UPBGE'yi kullanıcı hesabına kurar; yönetici izni gerekmez. İlk kurulumda internet bağlantısı gerekir. `blenderplayer.exe` varsa oyun doğrudan açılır; yoksa sahne Blender'da açılır ve oyun penceresi için `P` tuşuna basılır. Kurulum aynı makinede bir kez yapılır; doğrulanmış indirme dosyaları sonraki çalıştırmalar için önbellekte kalır. Elle kurulum için resmi bağlantı: <https://github.com/UPBGE/upbge/releases/tag/v0.50>.

```powershell
.\Baslat.bat
```

Kontroller: `1` Simit, `2` Çaydanlık, `3` Lokum seçer; bir yuvaya tıklayarak seçili kuleyi kurar. Oyun, hazırlık sırasında kule kurmana izin verir; `Space` veya `Enter` ile başlar. `R` oyunu yeniden başlatır. Oyun saniyede 10 tick ilerler.

Oyun varsayılan olarak `deneme_verileri/veri_1` verisini kullanır. Başka bir seviye ile göstermek için Blender'da `GameController` nesnesinin `data_dir` değerini (`deneme_verileri/veri_2` gibi) değiştirin. Yol, yuvalar ve semaver bu dosyalardan oyun başlangıcında kurulur.

Sahneyi yeniden oluşturmak için UPBGE 0.50 `blender.exe` dosyasını proje klasöründe çalıştırın. Mantık tuğlası operatörleri arka plan modunda çalışmadığı için `--background` kullanmayın:

```powershell
& 'C:\UPBGE\blender.exe' --factory-startup --python .\create_scene.py
```

`kurallar.py` içinde `bge` veya `bpy` kullanılmaz; oyun motoru bağlantısı `oyun_bge.py` ile sınırlıdır.
