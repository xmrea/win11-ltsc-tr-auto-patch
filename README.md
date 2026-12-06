# Windows 11 Enterprise LTSC 2024 (TR-TR) Auto Patch

Bu depo, orijinal **Türkçe (`tr-TR`) Windows 11 Enterprise LTSC 2024** ISO dosyasını Microsoft'un en güncel aylık kümülatif güncelleştirmeleriyle (Cumulative Update / SSU / .NET / WinRE) otomatik olarak entegre edip **GitHub Releases** üzerinde yayınlar.

## Nasıl Çalışır?

1. **Güncelleme Kontrolü (`schedule` / `workflow_dispatch`):**
   * Her gün otomatik olarak (`06:00 UTC` / `09:00 TR`) `adavak/Win_ISO_Patching_Scripts` deposundaki `script_26100_x64.meta4` KB listesini kontrol eder.
   * Son yayınlanan Release içindeki `META4_HASH` ile karşılaştırır; yeni kümülatif güncelleme yoksa indirme yapmadan işlemi atlar.
2. **Temel ISO İndirme ve Doğrulama:**
   * Yeni güncelleme tespit edildiğinde `.github/version-config.json` içindeki uzak bağlantıdan (Buzzheavier + yedek kaynak) ham `tr-TR` ISO dosyasını indirir.
   * Dosyanın bozulmadığından emin olmak için **SHA-256** doğrulamasından (`60de55d7980613bb52e8c8c55d9357bdfe3446df3803ec1b23b40ffc4b3eaa48`) geçirir.
3. **Yama Entegrasyonu:**
   * `Win_ISO_Patching_Scripts` (`W10UI`) aracılığıyla en güncel yamaları `install.wim` ve `winre.wim` imajlarına uygular.
   * Derlenen ISO'nun gerçekten güncellendiğini doğrulamak için kaynak build numarası ile çıktı build numarasını karşılaştırır.
4. **Paketleme ve Yayınlama:**
   * GitHub Releases tek dosya sınırını (2 GB) aşmamak için güncel ISO'yu `7-Zip` ile 2000 MB'lık `.7z.001`, `.7z.002` parçalarına böler, SHA-256 özetini ekler ve yeni Release oluşturur.

## İndirilen Parçalar Nasıl Birleştirilir?

1. Releases sayfasından aynı sürüme ait tüm `.7z.001`, `.7z.002`, ... dosyalarını aynı klasöre indirin.
2. **7-Zip** ile sadece `.7z.001` dosyasına sağ tıklayıp **Extract Here / Buraya Ayıkla** deyin.
3. Çıkan `.iso` dosyasının SHA-256 değerini Release açıklamasındaki değerle karşılaştırıp doğrulayabilirsiniz.

## Manuel Çalıştırma Seçenekleri

Actions sekmesinden **Run workflow** dediğinizde iki seçenek sunulur:
* **`force_build`**: Yeni yama çıkmasa bile mevcut yamalarla yeniden ISO derler.
* **`ini_mode`**:
  * `wim` *(varsayılan)*: `ini/W10UI.ini` kullanır (`install.wim`, daha hızlı derleme).
  * `esd`: `myini/W10UI.ini` kullanır (`install.esd`, daha küçük ISO boyutu).
  * `default`: `Win_ISO_Patching_Scripts` içindeki varsayılan yapılandırmayı kullanır.

## Kurulum Notu

Workflow'un otomatik tag ve Release oluşturabilmesi için depo ayarlarından:
`Settings → Actions → General → Workflow permissions` bölümünde **Read and write permissions** seçeneğinin aktif olması gerekir.

## Teşekkür

* [adavak/Win_ISO_Patching_Scripts](https://github.com/adavak/Win_ISO_Patching_Scripts)
* [abbodi1406/W10UI](https://github.com/abbodi1406/W10UI)
