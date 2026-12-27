# Almancı Simulator

İstanbul'da geçen, üçüncü şahıs, mobil 3B mahalle komedisi. Orhan Dönmez Duisburg'dan leasing arabayla izne gelir; işten çıkarıldığını kimseye söylememiştir.
Hava at ki foyan çıkmasın, ama hava attıkça herkes senden daha çok para bekler.

- **Hikâye:** 13 bölüm, üç son. **Serbest mod:** iş, kahve, tavla, akraba, araba bakımı, sonsuz gün.
- **Mekân:** gerçek Fener–Balat planından kurulan kurmaca "Fıstıklı Mahallesi".
- Unity 6000.3.31f1, URP, Android (ARM64). Modeller Blender 4.5 betikleriyle üretilir.

## Çalıştırma
1. Projeyi Unity 6000.3.31f1 ile aç.
2. Üst menüden **Almancı → 1 Her şeyi kur** (malzeme, hazır nesne, sahne).
3. `Assets/Scenes/Oyun.unity` sahnesinde Oynat'a bas. APK için **Almancı → 3 APK çıkar**.

Komut satırı: `Unity -batchmode -quit -projectPath . -executeMethod Kurucu.Kur`, ardından `-buildTarget Android -executeMethod Kurucu.Apk`.

## Klasörler
| Yer | İçerik |
|---|---|
| `Assets/Scripts` | Oyun kodu |
| `Assets/Editor/Kurucu.cs` | Projeyi sıfırdan kuran betik |
| `Assets/Resources/Data` | Senaryo, harita, halay verisi |
| `Tools/blender` | Karakter (`insan.py`, `kadro.py`), mahalle, araç, eşya, iç mekân, hareket üreticileri |
| `Tools/voice`, `Tools/audio` | Seslendirme, efekt ve müzik üretimi |
| `docs` | Tasarım, araştırma, kaynak ve lisanslar |

## Belgeler
[Tasarım](docs/TASARIM.md) · [Araştırma](docs/ARASTIRMA.md) · [Kaynaklar ve lisanslar](docs/KAYNAKLAR.md)
