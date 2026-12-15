# Phase 3 M2 — rencana validasi lockfile baca-saja

Status: **implementasi baca-saja tersedia untuk review; penerimaan akhir bersyarat**. Pemeriksaan lockfile, perbandingan isi dengan pin terpilih, dan integrasi opsional `plan`/`doctor` tersedia; pembuktian independen asal publisher dan pengujian host/OS tambahan belum tersedia. Lihat [kontrak dan batasannya](phase-3-m2-lockfile-v1.md) serta [review M2](../reviews/phase-3-m2-read-only-review.md). Rencana ini melengkapi [kontrak state dan transaksi](phase-3-state-transaction-contract.md) serta [rencana Manager](phase-3-manager-v1-plan.md). Persetujuan atas rancangan ini tidak dengan sendirinya mengizinkan instalasi, perubahan konfigurasi host, atau eksekusi kode pihak ketiga.

## Hasil yang dituju

Pemilik proyek dapat memeriksa apakah lockfile yang disiapkan secara terpisah memiliki format dan bukti yang memadai untuk ditinjau. Pemeriksaan ini bersifat lokal dan baca-saja. Hasilnya tidak membuktikan identitas publisher, mengesahkan review, memasang skill, atau membuktikan skill dapat dijalankan oleh host.

## Urutan pekerjaan

1. **Tetapkan kontrak.** Setelah keputusan pemilik, tetapkan versi schema, lokasi file, arti setiap field, batas ukuran dan input, serta aturan pencocokan registry. Tentukan data dan bukti mana yang wajib untuk setiap keputusan. Buat contoh validasi sintetis; contoh tidak menjadi bukti untuk Superpowers atau GStack.
2. **Tambah validasi baca-saja.** Perluas Manager yang ada, gunakan parser dan registry kanonikal yang sudah tersedia, serta pisahkan pemeriksaan format dari pemeriksaan bukti. Tolak versi tidak dikenal, duplicate key, input ambigu, path di luar batas yang disetujui, dan symlink yang tidak dapat ditangani dengan aman. Jangan membuat lockfile secara otomatis atau menghubungi jaringan.
3. **Laporkan hasil secara eksplisit.** Output yang dapat dibaca mesin dan manusia membedakan format valid, bukti tidak tersedia, data bertentangan, dan status kompatibilitas host `NOT_VERIFIED`. Bukti review yang hanya berupa pernyataan lokal ditandai self-attested. Data yang dibutuhkan tetapi belum dapat diperiksa harus menghasilkan `BLOCKED`, bukan sukses instalasi.
4. **Integrasikan dengan `plan` dan `doctor`.** Gunakan hasil validasi sebagai input tanpa mengubah arti output atau exit code lama secara diam-diam. `plan` tetap `BLOCKED` selama efek instalasi atau otorisasi belum terbukti. Hindari duplikasi policy dan jangan menaikkan status host hanya karena file tersedia.
5. **Uji dan review.** Gunakan fixture sementara dan jalankan tes Manager serta regresi lengkap. Bandingkan isi direktori proyek sebelum dan sesudah uji baca-saja. Catat keterbatasan OS dan host yang benar-benar tersedia. Review hasil sebelum mengusulkan kemampuan mutasi.

Nama perintah dan schema awal dijelaskan dalam kontrak M2; kompatibilitas perintah yang sudah ada diuji melalui regresi. Schema masih dapat berubah berdasarkan hasil audit sebelum sign-off.

## Kriteria penerimaan M2

- Lockfile sintetis yang lengkap dapat diperiksa secara deterministik; hasil menyebut cakupan dan batas pemeriksaan.
- Versi schema tidak dikenal, duplicate key, provider/sumber yang tidak cocok, pin atau digest yang tidak sesuai, serta bukti wajib yang tidak tersedia menghasilkan alasan yang dapat ditindaklanjuti dan mencegah keputusan siap instalasi.
- Status self-attested tidak diperlakukan sebagai verifikasi independen; `NOT_VERIFIED` tidak menjadi `PASS` tanpa bukti yang relevan.
- Pengujian mencakup input hilang/rusak, path traversal, symlink, perubahan input saat pemeriksaan bila dapat disimulasikan, dan batas ukuran. Bila OS tidak mendukung jaminan yang diperlukan, hasilnya menyebut keterbatasan dan berhenti aman.
- Tidak ada penulisan ke proyek target atau pengaturan global, akses jaringan, instalasi, atau eksekusi vendor. Fixture diletakkan di direktori sementara yang terisolasi.
- Tes Manager dan tes regresi yang relevan lulus, dengan perintah dan hasil aktual dicatat. Kegagalan maupun host yang tidak tersedia dilaporkan apa adanya.

## Di luar cakupan M2

Implementasi `apply`, `install`, `uninstall`, backup, rollback, approval terautentikasi, pembuktian identitas publisher, dan integrasi host nyata memerlukan rancangan, pengujian, serta otorisasi yang sesuai pada tahap selanjutnya. Tidak ada versi atau commit vendor yang disetujui oleh dokumen ini.
