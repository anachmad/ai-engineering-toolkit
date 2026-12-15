# Phase 3 M2 — kontrak awal lockfile v1

Pemilik menyetujui penyimpanan project-local, fail-closed, kepemilikan file buatan Manager, dan pemilik sebagai pihak yang menyetujui instalasi. Mekanisme otorisasi yang dapat dipercaya masih harus dirancang sebelum mutasi. Implementasi ini hanya pemeriksaan baca-saja; tidak menyetujui atau memasang provider.

Jalankan dari checkout toolkit dengan Python 3.11+:

```sh
python3 -B -m manager check-lock --path /path/ke/proyek
```

Perintah membaca `.engineering/toolchain.lock.json` jika tersedia. File JSON maksimal 131072 byte memiliki `schema_version: 1` dan daftar `entries` yang tidak kosong. Setiap entry memiliki string `provider_id`, `host` (`codex` atau `claude`), `scope` (`project`), `source`, `resolved_commit` (40 digit heksadesimal kecil) dan `tree_sha256` (64 digit heksadesimal kecil). Kombinasi provider/host/scope harus unik; provider dan source harus cocok dengan registry kanonikal. Pin yang telah disetujui di registry, jika ada, harus cocok. Selain keenam field tersebut hanya objek `review` opsional yang diterima; duplicate JSON key ditolak.

Jika dicantumkan, `review` harus berisi tepat sembilan string yang tidak kosong: `reviewer`, `publisher`, `instructions`, `executables`, `dependencies`, `permissions`, `network`, `hooks`, dan `license`. Masing-masing adalah referensi atau keterangan review, maksimal 1024 karakter. Jangan menyimpan secret. Output hanya menyebut `SELF_ATTESTED` jika semua field tersedia, atau `NOT_PROVIDED` jika tidak ada. Isi dan identitas reviewer tidak diautentikasi; kelengkapan field bukan bukti bahwa review atau persetujuan benar-benar terjadi.

`format_status: VALID` hanya menyatakan bentuk dan kecocokan yang diperiksa; nilai pin belum dibuktikan terhadap sumber atau isi lokal. Review, kompatibilitas host dan asal sumber tetap `NOT_VERIFIED`. Semua hasil saat ini `BLOCKED`, exit 1, dan `installation_authorized: false`: bahkan lock sintetis berformat benar bukan bukti review, persetujuan, atau kesiapan instalasi. Kesalahan pemanggilan CLI menghasilkan exit 2. Tidak ada jaringan, eksekusi vendor, pembuatan file atau mutasi proyek.

Untuk setiap entry berformat valid, `pin_evidence` membedakan `NO_APPROVED_PIN` dari `MATCHES_REGISTRY` untuk commit dan digest. Kecocokan ini hanya perbandingan nilai dengan konfigurasi kanonikal, bukan pengesahan bahwa isi lokal cocok dengan digest atau commit berasal dari publisher. Ketidakcocokan pin yang terdaftar menyebabkan format `INVALID`. Tidak ada pernyataan pengguna yang dinaikkan menjadi bukti independen.

Untuk menyertakan pemeriksaan lockfile dalam laporan `plan` atau `doctor`, tambahkan `--check-lock`, contohnya:

```sh
python3 -B -m manager doctor --path /path/ke/proyek --agent codex,claude --profile standard --check-lock
```

Opsi ini melaporkan `PRESENT_UNVERIFIED` untuk pasangan provider dan host yang tercantum dalam lockfile berformat valid, `MISSING` bila tidak tercantum, dan `NOT_VERIFIED` jika lockfile tidak valid atau tidak dapat dibaca. `PRESENT_UNVERIFIED` tidak membuktikan instalasi, keaslian, atau dukungan host. Kedua perintah dengan opsi ini menghasilkan `BLOCKED` dan exit 1 karena bukti belum terverifikasi. Tanpa opsi ini perilaku perintah sebelumnya dipertahankan.

Pemeriksaan isi lokal dapat dilakukan secara eksplisit dengan digest yang disediakan pengguna:

```sh
python3 -B -m manager check-content --path /path/ke/proyek --content candidate --expected-sha256 DIGEST_64_KARAKTER
```

Untuk membandingkan isi dengan entry lockfile tertentu, gunakan:

```sh
python3 -B -m manager check-locked-content --path /path/ke/proyek --content candidate --provider gstack --agent codex
```

Perintah memilih entry unik berdasarkan provider, agent dan project scope, memvalidasi seluruh lockfile, lalu membandingkan isi dengan digest entry. Jika entry tidak ada, lockfile tidak valid, atau lockfile/policy terdeteksi berubah, hasilnya `NOT_VERIFIED`. Kecocokan dengan lockfile tetap tidak membuktikan sumber asli, commit, approval, atau kompatibilitas host.

Pada kedua perintah, `--content` harus menunjuk direktori relatif di dalam proyek. Pemeriksaan menolak symlink, hardlink, file khusus dan perpindahan filesystem yang terdeteksi; membatasi 1.024 item, kedalaman 32, 8 MiB per file dan 64 MiB total; serta memeriksa perubahan metadata saat membaca. Hasil `MATCH` atau `MISMATCH` membandingkan isi terhadap digest yang dinyatakan, yang masih belum diverifikasi secara independen. Keduanya tetap `BLOCKED` dan exit 1. Perhitungan mengikuti algoritme isi/nama file `orchestration.core.tree_hash`, yang tidak memasukkan metadata, folder kosong, maupun permission ke digest.

Pemeriksaan perubahan bersamaan tidak menjamin snapshot atomik atau perlindungan terhadap semua perubahan yang disengaja, mount bind pada device yang sama, atau filesystem yang tidak dipercaya. Validasi ini belum layak sebagai dasar instalasi. Pembuktian commit terhadap publisher, autentikasi review dan pemetaan approval belum diimplementasikan. Filesystem non-Linux belum diverifikasi. Pada sistem tanpa API penanganan path yang diperlukan, pemeriksaan berhenti dengan `BLOCKED`.
