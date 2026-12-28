# Yasal boy ya da yasak tarihi değişince

Telefondan da yapılır, uygulamayı güncellemek gerekmez.

1. `kurallar.json` dosyasını aç, kalem simgesine bas.
2. Balığın satırını bul, yalnız değişen yeri düzelt:
   - `"boy": 25` en küçük boy, cm. Boy sınırı yoksa `null`.
   - `"enCok": "5 kg"` ya da `"3 adet"` kişi başı günlük.
   - `"yasak": "15 Nisan - 15 Mayıs"` yasak dönemi. Yoksa `null`, tamamen yasaksa `"hep"`.
   - `"not"` ve `"yasakNotu"` ekranda görünen açıklama.
3. En üstteki `"kontrol"` yazısına bugünün ayını yaz: `"Mart 2027"`.
4. **Commit changes** düğmesine bas. Uygulamalar en geç birkaç saat içinde, açılınca yenisini alır.

Listede olmayan bir tür tamamen yasaklanırsa `"yeniYasak": ["Türün adı"]` yaz. Herkese duyuru için `"duyuru"` alanını kullan. Yeni tebliğ çıkarsa `"gecerli"` alanına bitiş gününü yaz: `"2032-08-31"`.

Tırnak ve virgülleri bozma. Bozulan satırda uygulama kendi içindeki eski bilgiyi gösterir, dosyanın tamamı bozulursa en son sağlam halini kullanır.

Yalnız Resmî Gazete'de okuduğunu yaz. Kaynak: Tarım ve Orman Bakanlığı, 6/2 numaralı tebliğ ve değişiklikleri.
