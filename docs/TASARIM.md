# Almancı Simulator – Tasarım

Mobil (Android, yatay), 3B, **üçüncü şahıs**, İstanbul'da geçen hikâyeli + serbest dolaşımlı mahalle komedisi.
Unity 6000.3 LTS, URP, tek geçişli kendi gölgelendiricimiz (`Almanci/Dokulu`). Bütün modeller `Tools/blender` betikleriyle Blender'da üretilir. Mekân gerçek Fener–Balat planından gelir.

## Öz
Orhan Dönmez (48, Duisburg). 8 yaşında gitmiş, 26 yıl fabrikada üç vardiya. Haziranda işten çıkarıldı, **kimseye söylemedi**.
İzne leasing arabayla geldi; taksidi ödenmezse araba çekilir. Soyadı bir espri: "kesin dönüş" der ama soyadı *Dönmez*.

**Ana gerilim (tek cümle):** Hava at ki foyan çıkmasın, ama hava attıkça herkes senden daha çok para bekler.

- **Hava** (0–100): mahallenin gözündeki yerin. Yükseldikçe esnaf "gurbetçi tarifesi" uygular (çarpan 1.0→1.9), akraba daha çok ister.
- **Foya** (0–100): şüphe. Gizli işte görülmek, taksidi kaçırmak, tutarsız konuşmak artırır. 100 olunca foyan çıkar: hava yarıya iner, mahalle dalga geçer, oyun bitmez.
- **Tokluk, Enerji**: hafif ihtiyaçlar, ceza değil ritim.
- **€ ve TL**: kur her gün oynar; döviz bürosu "komisyonsuz" der.

## Mizah ilkesi
İçeriden ve sevecen. Komik olan görgüsüzlük değil; iki memleket arasında kalmak, 11 ay işçi 1 ay ağa olmak.
Etnik/dini aşağılama, küfür, gerçek kişi ve gerçek marka yok. Mahalleli de sütten çıkmış ak kaşık değil.

## Hikâye (12 görev)
0. **Sınır** – Kapıkule kuyruğu, gümrük memuru: "Bu kadar çikolata kime?"
1. **Kornayla Giriş** – mahalleye ağır ağır gir, herkes görsün.
2. **Bagaj Açılıyor** – hediyeleri doğru akrabaya dağıt.
3. **Bir Tabak Daha** – Halime Hala'nın sofrası, ikrama direnme.
4. **Oralar Nasıl?** – kahvehane; "Oralar kötü yeğenim." / "E dön o zaman." / "Kurulu düzenim var."
5. **Kur Kaç?** – döviz, bakkalda pazarlık.
6. **Senin Daire** – 10 yıldır para yolladığı daire: temel, demir filizi, bir de el arabası.
7. **Taksit Günü** – Frau Krüger arar. Kimseye görünmeden para kazan.
8. **Dayı Bi Tur** – Emre arabayı ister; yabancı plakayı yeğen kullanamaz.
9. **Düğün** – takı, anons, halay.
10. **Kaba İnşaat Gerçeği** – para Halime Hala'nın ameliyatına gitmiş. Onlar da ondan saklamış: "Üzülürsün dedik."
11. **Foya** – aile sofrası, itiraf.
12. **Karar** – *Dön* (bir tas su, bagajda salça) / *Kal* (Duisburg Tost büfesi) / *Altı ay orda altı ay burda*. Sonra oyun serbest devam eder.

Tema: iki taraf da birbirine hava atıyormuş.

**Serbest mod:** hikâye olmadan açık dünya; iş, kahve, tavla, akraba, hava turu, araba bakımı, sonsuz gün.

## Hırt Simulator'dan ders
Korunan ilke: tek cümlelik gerilim, görünen hedef, kısa sokak ağzı. Eksiklerini kapatıyoruz: gerçek seslendirme, hikâye, yokuşlu ve
asimetrik harita, girilebilen mekânlar, tekrar etmeyen sohbet, hikâye sonrası amaç. Kopyalanmayan: adlar, çeteler, tefeci+motor girişi, soygun, "tagsi", arayüz görünümü.

## Gidemeyen: Kuzen Cenk
Orhan'ın aynası. 33 yaşında, dört yıldır "gidiyor". Mavi evrak dosyası, kelime kartları, Berlin'e ayarlı saat, kapıda üstüne menekşe konmuş bavul.
Komik olan umudu değil, sabrı. Orhan'dan davet yazısı ister; Orhan işsiz olduğunu söyleyemediği için ya söz verir ya "oralar kötü" der.
İtiraftan sonra: "Ben dört senedir gidiyom diyom, gitmiyom. Sen gelmişim diyosun, gelmemişsin. Ödeşmişiz." Hikâye bitince randevusu çıkar: öbür senenin çarşambası.
Belge sahteciliği, kaçak gidiş, kurum ya da ülke suçlaması yok. Şaka randevu beklemekle sınırlı.

## Dilara
24, Köln doğumlu. Sosyal medyadaki "Dilara" tipi: ortadan ayrık simsiyah saç, kalıp kaş, dudak kalemi, halka küpe. Gerçek kişiye benzetilmedi.
Şaka görünüşüne değil, herkesin onu bir bakışta tanımasına: "Ağzımı açmadım daha. Kirpikten mi?"

## Hassasiyet ve hukuk
- Başörtülü karakterler yalnız mahallenin doğal parçası: konuşmaz, laf atmaz, şakanın konusu olmaz. Cami de yalnız mekândır.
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
