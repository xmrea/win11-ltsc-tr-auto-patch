# Windows 11 Enterprise LTSC 2024 (TR-TR) Auto Patch

Bu depo, orijinal **Türkçe (`tr-TR`) Windows 11 Enterprise LTSC 2024** ISO dosyasını Microsoft'un en güncel aylık kümülatif güncelleştirmeleriyle (Cumulative Update / SSU / .NET / WinRE) otomatik olarak entegre edip **GitHub Releases** üzerinde yayınlar.

## İndirme ve Kullanım

1. Releases sayfasından aynı sürüme ait tüm `.7z.001`, `.7z.002`, ... dosyalarını aynı klasöre indirin.
2. **7-Zip** ile sadece `.7z.001` dosyasına sağ tıklayıp **Extract Here / Buraya Ayıkla** deyin.
3. Çıkan `.iso` dosyasının SHA-256 değerini Release açıklamasındaki değerle karşılaştırıp doğrulayabilirsiniz.

---

## Nasıl Çalışır?

1. **Güncelleme Kontrolü (`schedule` / `workflow_dispatch`):**
   * Her gün otomatik olarak (`06:00 UTC` / `09:00 TR`) `adavak/Win_ISO_Patching_Scripts` deposundaki `script_26100_x64.meta4` KB listesini kontrol eder.
   * Son yayınlanan yamalı Release içindeki `META4_HASH` ile karşılaştırır; yeni kümülatif güncelleme yoksa indirme ve derleme yapmadan işlemi atlar.
2. **Temel ISO İndirme ve Doğrulama:**
   * Yeni güncelleme tespit edildiğinde bu deponun `base-ltsc2024-tr` Release'indeki parçalı ham `tr-TR` ISO dosyasını indirip birleştirir.
   * Dosyanın bütünlüğünden emin olmak için **SHA-256** doğrulamasından (`60de55d7980613bb52e8c8c55d9357bdfe3446df3803ec1b23b40ffc4b3eaa48`) geçirir.
3. **Yama Entegrasyonu ve Optimizasyon:**
   * `Win_ISO_Patching_Scripts` (`W10UI`) aracılığıyla en güncel yamaları `install.wim` ve `winre.wim` imajlarına uygular (`LtscAddEP = 1` ile 26H2 / `26300` servis dalına yükseltme desteklenir).
   * `Cleanup = 1` ve `ResetBase = 2` ayarlarıyla gereksiz güncelleme artıklarını temizler.
   * Çıktı ISO'nun gerçekten güncellendiğini doğrulamak için kaynak build numarası ile çıktı build numarasını karşılaştırır.
4. **Paketleme ve Yayınlama:**
   * GitHub Releases tek dosya sınırını (2 GB) aşmamak için güncel ISO'yu `7-Zip` ile 2000 MB'lık `.7z.001`, `.7z.002` parçalarına böler, SHA-256 özetini ekler ve yeni Release oluşturur.

## Manuel Çalıştırma Seçenekleri

Actions sekmesinden **Run workflow** dediğinizde aşağıdaki seçenekleri özelleştirebilirsiniz:

* **`force_build`** *(varsayılan: kapalı)*: Yeni yama çıkmasa bile mevcut yamalarla yeniden ISO derler.
* **`compression_type`** *(Sıkıştırma türü)*:
  * `ESD (küçük boyut, yavaş - varsayılan)`: `install.esd` (`wim2esd = 1`) + 7-Zip sıkıştırmasız bölme (`-mx0`). En küçük ISO boyutunu üretir (~4 GB), ancak sıkıştırma nedeniyle derleme daha uzun sürer.
  * `WIM (büyük boyut, hızlı)`: `install.wim` (`wim2esd = 0`) + 7-Zip düşük/hızlı sıkıştırma (`-mx3`). ISO WIM formatında kalır, indirilecek Release parçaları biraz küçültülür.
  * `KAPALI (sıkıştırmasız)`: `install.wim` (`wim2esd = 0`) + 7-Zip sıkıştırmasız bölme (`-mx0`). Ekstra sıkıştırma yapmaz, en hızlı derlemedir.
* **`skip_edge`** *(varsayılan: açık)*: Edge kurulumunu atlar (`SkipEdge = 1`).
* **`skip_webview`** *(varsayılan: açık)*: WebView kurulumunu atlar (`SkipWebView = 1`).
* **`net35`** *(varsayılan: kapalı)*: `.NET Framework 3.5` entegre eder (`Net35 = 1`).
    
Workflow'un otomatik tag ve Release oluşturabilmesi için depo ayarlarından:
`Settings → Actions → General → Workflow permissions` bölümünde **Read and write permissions** seçeneğinin aktif olması gerekir.

## Teşekkür

* [adavak/Win_ISO_Patching_Scripts](https://github.com/adavak/Win_ISO_Patching_Scripts)
* [abbodi1406/W10UI](https://github.com/abbodi1406/W10UI)
