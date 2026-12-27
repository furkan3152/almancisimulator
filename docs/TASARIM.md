# Almancı Simulator – Tasarım

Mobil (Android, yatay), 3B, **üçüncü şahıs**, İstanbul'da geçen hikâyeli + serbest dolaşımlı mahalle komedisi.
Unity 6000.3 LTS, URP, tek geçişli kendi gölgelendiricimiz (`Almanci/Dokulu`). Bütün modeller `Tools/blender` betikleriyle Blender'da üretilir. Mekân gerçek Fener–Balat planından gelir.

## Öz
Orhan Dönmez (48), Almanya'da fabrikada bantta çalışır ve **orada mutludur**: işi belli, evi sıcak, pazar günü mangal. Ama mahallede "oralar kötü" der, çünkü güzel derse akrabalar gelir.
Övülmeye dayanamaz. "Büyük adam" dendiğinde "bir daha söyle" der. Memlekette gördüğü her şeyi över: yolu, köprüyü, bankı, hizmeti. Altındaki araba kiralıktır ve bunu kimse bilmez.

**Hedef (tek cümle):** Alkışa dayanamayıp yeğeninin düğününü üstlendi; cebinde para yok, on günde altmış bin lira bulacak ve kimse çalıştığını görmeyecek.

- **Düğün defteri** (0–60.000 TL): salon 20.000, takı 15.000, gelinlik 12.000, yemek 13.000. Ekranda hep durur. Gün dolarsa düğün üç gün ertelenir, hava düşer; oyun bitmez.
- **Hava** (0–100): mahallenin gözündeki yerin. Yükseldikçe esnaf "gurbetçi tarifesi" uygular (1,0→1,9).
- **Şüphe** (0–100): gizli işte tanıdığa görünmek artırır. 100 olunca foya çıkar: hava yarıya iner.
- **Tokluk, Enerji**: hafif ihtiyaçlar, ceza değil ritim. **€ ve TL**: kur her gün oynar.

## Mizah ilkesi
İçeriden ve sevecen. Komik olan görgüsüzlük değil; iki memleket arasında kalmak, 11 ay işçi 1 ay ağa olmak.
Etnik/dini aşağılama, küfür, gerçek kişi ve gerçek marka yok. Mahalleli de sütten çıkmış ak kaşık değil.
Şaka tek okuyuşta anlaşılır. İma, bilmece ve iç espri yok. Her söz en çok bir cümle ya da iki kısa cümledir.

## Hikâye
0. **Sınır** – Melisa arar: araba kiralık. Gümrük memuru bagajı sorar.
1. **Kornayla Giriş** – Boğaz, köprü, telefon; aile kapıda bekler.
2. **Hediyeler** – herkese doğru hediyeyi ver.
3. **Akşam Sofrası** – "Almanya nasıl?" "Kötü." "E dön." "Kurulu düzenim var." Emre, Elif'i istediğini söyler.
4. **Mahalleyle Tanış** – bakkal Kadir, Elif, kıraathane, Hollandacı Rüstem ile zar.
5. **Kız İsteme** – berber, takım elbise, tuzlu kahve. Orhan gaza gelir: "Düğünü ben yapıyorum!" **Serbest gezinti burada açılır.**
6. **Salon** – Tayfun'un hesabı, gizli işler, ilk 20.000.
7. **Takılar** – kuyumcu; kiralama şirketi arar.
8. **Emre ve Araba** – polis, "araba kiralık mı?"
9. **Gece İşi** – yanındaki hamal Rüstem çıkar; onun arabası da kiralık.
10. **Bütün Mahalle Duydu** – bin kişi gelecek, 30.000 daha lazım. Sofrada foya çıkar. "Biz arabayı görmeye çıkmıyoruz, seni özlüyoruz." Yemeği mahalle pişirir.
11. **Düğün** – konvoy, takı, halay.
12. **Karar** – dön, kal ya da altı ay orada altı ay burada. Oyun serbest devam eder.

**Serbest gezinti:** yeni oyuncuya kapalıdır; mahalleyle tanışınca (5. bölüm sonu) açılır.
**Yan uğraşlar:** memleketi öv (8 yer), turist gezdirme, simit, koli, gelin arabası, tavla, hava turu, Cenk'in kelime kartları.

## Hırt Simulator'dan ders
Korunan ilke: tek cümlelik gerilim, görünen hedef, kısa sokak ağzı. Eksiklerini kapatıyoruz: gerçek seslendirme, hikâye, yokuşlu ve
asimetrik harita, girilebilen mekânlar, tekrar etmeyen sohbet, hikâye sonrası amaç. Kopyalanmayan: adlar, çeteler, tefeci+motor girişi, soygun, "tagsi", arayüz görünümü.

## Gidemeyen: Kuzen Cenk
33 yaşında, yıllardır Almanya'ya gitmek ister, gidemez. Kelime kartlarıyla Almanca çalışır, çoğu zaman Orhan'dan iyi bilir. Komik olan umudu değil, sabrı.
Belge sahteciliği, kaçak gidiş, kurum ya da ülke suçlaması yok. Şaka randevu beklemekle sınırlı.

## Dilara
24, Köln doğumlu. Sosyal medyadaki "Dilara" tipi: ortadan ayrık simsiyah saç, kalıp kaş, dudak kalemi, halka küpe. Gerçek kişiye benzetilmedi. Şaka görünüşüne değil, her yere randevuyla gitmesine.

## Hassasiyet ve hukuk
- Başörtülü karakterler yalnız mahallenin doğal parçası: konuşmaz, laf atmaz, şakanın konusu olmaz. Cami de yalnız mekândır.
- Orhan yolu, köprüyü, hizmeti genel sözlerle över ("devlet düşünüyor", "adamlar yapıyor"). Parti, kişi, kurum ve seçim adı geçmez; övgünün ardından yönetimle alay edilmez, şaka hep Orhan'a döner.
- Kız istemedeki geleneksel söz ("Allah'ın emri…") ciddi söylenir, şakası yapılmaz.
- Din, siyaset, etnik köken, gerçek kişi, gerçek marka ve gerçek dükkân adı yok. Polis ve gümrük sahnesinde rüşvet yok.
- Kumar yok: tavla ve zar çayına, yemeğine. Gerçek parayla satın alma yok.
- 18 yaşından küçükler (Melisa, çocuklar) sade ve gündelik giyinir.
- Harita, model ve ses kaynaklarının lisansı `docs/KAYNAKLAR.md` dosyasında.

## Ses ilkesi
Seslendirme sanatçısı gibi değil, telefonla kaydedilmiş gibi: kısa cümle, yutkunma, duraksama. Aynı anda tek kişi konuşur;
sohbet sırasında sokak sesleri kısılır, laf atmalar susar. Bir laf, torbadaki diğerleri bitmeden tekrar etmez.

## Bütçe ve akıcılık
Oyuncu ≤9.000 üçgen, yan kişi ≤6.500, araç ≤4.500, bina ≤1.200, özel yapı ≤3.500. Karede ≤200 bin üçgen, APK hedefi <200 MB.
Karakter başına tek ağ ve tek doku; eşyalar ortak atlas kullanır. Küçük eşya, kişi ve araç kendi mesafesinde kesilir, arkada kalan bina çizilmez (örtme hesabı).
**Oto kademe:** oyun telefona bakıp Hafif, Orta ya da Güzel ile başlar. Kare süresi uzarsa önce çözünürlüğü, sonra kademeyi düşürür, en sonda 30 kareye iner.
