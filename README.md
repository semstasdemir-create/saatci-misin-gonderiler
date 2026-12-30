# saatçi misin? gönderileri

`gonderiler/` içindeki klasörler ad sırasıyla paylaşılır. Her klasörde `video.mp4` veya `gorsel.jpg`, `aciklama.txt` ve isteğe bağlı `kapak.jpg` bulunur.

Otomatik paylaşım yalnızca depo değişkeni `PAYLASIM_ACIK` değeri `evet` ise çalışır. Erişim anahtarı `IG_TOKEN`, hesap numarası `IG_USER_ID` adıyla Actions secrets bölümünde durur; dosyalara asla yazılmaz.

`durum.json` içinde `basladi` olarak kalan gönderi yarıda kalmıştır; Instagram'dan kontrol edilmeden yeniden denenmez.
