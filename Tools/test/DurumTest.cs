using System;
using UnityEngine;
/// <summary>Para, taksit ve şüphe kurallarının testleri. Unity açmadan çalışır: Tools/test/calistir.sh</summary>
static class DurumTest
{
    static int hata, sayi; static void D(bool k, string ad) { sayi++; if (!k) { hata++; Console.WriteLine("KALDI: " + ad); } }
    static float Servet(Durum d) => d.tl + d.euro * d.kur;
    static int Main()
    {
        var d = new Durum { euro = 100, tl = 50 }; D(!d.TlOde(-5) && d.tl == 50, "eksi tutar ödenmez"); D(!d.EuroOde(-5) && d.euro == 100, "eksi euro ödenmez"); D(d.TlOde(50) && d.tl == 0 && d.euro == 100, "TL yeterse euroya dokunma"); D(!d.TlOde(1000000) && d.tl == 0 && d.euro == 100, "yetmeyen ödeme para eksiltmez");
        d = new Durum { euro = 480, tl = 0, gun = 5, taksitGunu = 7 }; D(d.TaksitOde() && d.euro == 0 && d.taksitGunu == 11 && d.taksitKacti == 0, "taksit ödenir, tarih ileri gider"); D(!d.TaksitOde() && d.taksitGunu == 11, "parasız taksit ödenmez");
        d = new Durum { gun = 7, taksitGunu = 7 }; D(d.GunAtla(new System.Random(1)) && d.taksitKacti == 1 && d.taksitGunu == 10, "son gün geçince taksit kaçar"); D(!d.GunAtla(new System.Random(1)), "ek süre içinde tekrar kaçmaz");
        d = new Durum { hava = 0 }; D(d.Fiyat(30) == 30, "hava sıfırken yerli fiyatı"); d.hava = 100; D(d.Fiyat(100) == 190, "hava yüzken 1,9 kat"); D(d.Fiyat(0) == 5, "en düşük fiyat");
        d = new Durum { foya = 95, hava = 60 }; D(d.FoyaEkle(5) && d.foya == 40 && d.hava == 30, "foya yüzde patlar"); D(!d.FoyaEkle(10), "sonra hemen patlamaz"); D(!d.FoyaEkle(-500) && d.foya == 0, "foya sıfırın altına inmez");
        d = new Durum { euro = 10, tl = 0 }; D(d.Bozdur(999) == Mathf.FloorToInt(10 * d.kur * .99f) && d.euro == 0, "olandan fazla bozulmaz"); D(d.Bozdur(-5) == 0, "eksi bozdurma yok");
        d = new Durum(); d.Isaretle("a"); d.Isaretle("a"); d.Isaretle(""); d.Isaretle(null); D(d.bayrak.Count == 1, "bayrak tekrarsız");
        // Rastgele 200.000 işlem: para eksiye düşmez, işlemden kâr çıkmaz, "ödeyebilir" doğru söyler.
        var r = new System.Random(48); d = new Durum(); for (int i = 0; i < 200000; i++)
        {
            if (i % 50 == 0) d = new Durum { euro = r.Next(0, 900), tl = r.Next(0, 9000), kur = 40 + (float)r.NextDouble() * 80 }; float o = Servet(d); int t = r.Next(0, 6000), n = r.Next(4); bool ode = d.Odeyebilir(t), ok = false; if (n == 0) { ok = d.TlOde(t); if (ok != ode) D(false, $"ödeyebilir tutmadı t={t}"); } else if (n == 1) ok = d.EuroOde(t % 500); else if (n == 2) d.Bozdur(t % 700); else { d.GunAtla(r); o = Servet(d); }
            if (d.tl < 0 || d.euro < 0) D(false, "para eksiye düştü"); if (Servet(d) > o + 1.5f) D(false, $"bedava para: {o} > {Servet(d)} işlem {n}"); if (d.hava < 0 || d.hava > 100 || d.foya < 0 || d.foya > 100 || d.kur < 40 || d.kur > 120) D(false, "sınır aşıldı"); if (hata > 8) break;
        }
        D(true, "rastgele"); Console.WriteLine($"{sayi} denetim, {hata} hata"); return hata;
    }
}
