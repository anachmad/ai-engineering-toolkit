# Panduan penggunaan AI Engineering Toolkit

Panduan ini ditujukan untuk Anda yang ingin memasang Playbook pada proyek, menyiapkan dokumen, dan memeriksa hasilnya. Anda dapat menjalankan perintah sendiri atau meminta bantuan Codex maupun Claude Code.

Teks dalam kotak bertanda `sh` adalah perintah untuk **terminal**. Teks dalam kotak bertanda `text` adalah contoh permintaan yang dapat Anda salin ke **percakapan dengan agent**. Jalankan perintah dari direktori repository **AI Engineering Toolkit**, kecuali jika langkahnya menyebutkan lokasi lain. Ganti path contoh dengan path proyek Anda.

Secara ringkas, Anda akan memasang salinan toolkit, membuat draft, mengisi dan meninjau isinya, lalu menjalankan audit dan validasi. Langkah-langkahnya dijelaskan di bawah.

## Sebelum mulai

Anda memerlukan Python **3.11 atau lebih baru**, salinan repository toolkit ini, serta Codex atau Claude Code jika ingin meminta bantuan agent. Periksa versi Python:

```sh
python3 --version
```

Jika `python3` lebih lama dari 3.11, gunakan interpreter yang lebih baru—misalnya `python3.11`—untuk semua perintah dalam panduan ini. Paket Python pihak ketiga tidak diperlukan.

Pilih profil bersama pemilik proyek:

| Profil | Kapan digunakan |
| --- | --- |
| `lean` | Proyek kecil dengan risiko rendah. |
| `standard` | Sebagian besar proyek; pilih mode dokumen arsitektur (SAD) `concise` atau `full`. |
| `business-critical` | Sistem dengan dampak bisnis, keamanan, operasional, atau hukum yang tinggi. |

Pilihan profil bukan persetujuan release. Lihat [standar dokumentasi](standards/documentation-standard.md) dan [quality gates](standards/quality-gates.yaml) untuk penjelasan lengkap.

## 1. Pasang toolkit bersama di proyek

Cara ini menempatkan satu salinan toolkit yang dimiliki proyek di `.engineering/toolkit/`. Codex dan Claude Code menggunakan standar yang sama dari salinan tersebut.

Untuk mencoba tanpa mengubah proyek Anda, buat direktori sementara. Jalankan dari repository toolkit:

```sh
mkdir -p /tmp/playbook-contoh
python3 -m playbook share --path /tmp/playbook-contoh
```

Untuk proyek Anda sendiri, ganti `/tmp/playbook-contoh` dengan path direktori proyek yang **sudah ada**. Perintah membuat salinan toolkit dan tautan skill pada `.agents/skills/` serta `.claude/skills/`. Perintah berhenti jika tujuan tersebut sudah ada; periksa isinya dan jangan hapus atau timpa konfigurasi existing secara otomatis. Jika penyalinan terhenti, periksa path yang dilaporkan sebelum mencoba lagi.

Salinan proyek merekam file toolkit pada saat `share` dijalankan, termasuk perubahan lokal yang belum di-commit. Review dan commit salinan serta tautannya bersama proyek jika tim memutuskan menggunakannya. Salinan ini tidak otomatis diperbarui ketika repository toolkit berubah; hash provenance tidak membuktikan approval atau release.

## 2. Buat dokumen awal

Dari repository toolkit, gunakan salinan yang baru dibuat untuk proyek contoh Standard:

```sh
python3 /tmp/playbook-contoh/.engineering/toolkit/playbook init \
  --path /tmp/playbook-contoh \
  --profile standard \
  --sad-mode concise \
  --name "Proyek Contoh"
```

Ganti `concise` dengan `full` jika itu pilihan pemilik proyek. Lean memakai SAD ringkas dan Business Critical memakai SAD lengkap. Untuk proyek yang memiliki antarmuka pengguna, tambahkan `--ui` saat inisialisasi. Untuk proyek baru, tanpa pilihan tersebut status UI dicatat sebagai `unknown`; jangan menganggapnya `no`. Untuk proyek yang sudah ada, tanpa pilihan tersebut pengaturan pada manifest tetap dipertahankan; gunakan `set-ui` untuk meninjau dan menerapkan perubahan.

Dokumen awal berada di `docs/`; manifest proyek berada di `.engineering/project.yaml`. Manifest adalah file yang mencatat pilihan proyek, seperti profil dan lokasi standar. Contohnya, Standard menghasilkan BRD (kebutuhan bisnis), PRD (kebutuhan produk), SRS (kebutuhan sistem), Implementation Plan, Security Review, dan Operations Runbook. Beberapa dokumen lain berlaku hanya untuk profil atau kebutuhan tertentu. `TBD` berarti informasi **belum ditentukan**; isi awal tersebut adalah draft, bukan kebutuhan bisnis, hasil tes, atau persetujuan yang sudah terjadi.

`init` hanya membuat file yang belum ada dan mempertahankan file existing. Manifest existing yang bertentangan dengan profil, pilihan UI, atau mode SAD yang diminta perlu ditinjau terlebih dahulu; jangan memaksakan penggantian. Untuk proyek tanpa salinan bersama, Anda dapat menjalankan `python3 -m playbook init ...` langsung dari repository toolkit, tetapi manifest akan menunjuk ke lokasi standar checkout tersebut.

### Jika UI belum ditentukan

Untuk proyek yang manifest-nya mencatat UI sebagai `unknown`, tinjau usulan perubahan:

```sh
python3 /tmp/playbook-contoh/.engineering/toolkit/playbook set-ui \
  --path /tmp/playbook-contoh --ui yes
```

Perintah menampilkan hash manifest dan perubahan yang diusulkan tanpa menerapkannya. Setelah pemilik menyetujui, jalankan kembali perintah yang sama dengan `--apply --expected-sha256` diikuti hash yang ditampilkan. Jika manifest berubah, ulangi preview. Dokumen UI existing tetap dipertahankan; memilih `no` tidak menghapusnya.

### Jika mode SAD Standard belum dipilih

Gunakan `set-sad-mode` untuk preview, lalu `--apply --expected-sha256` dengan hash hasil preview setelah disetujui. Jalankan `init` lagi untuk membuat draft arsitektur yang belum ada, dengan profil yang sesuai dengan manifest saat ini. Pilihan ini tidak mengubah file arsitektur existing. Contoh lengkap tersedia di [README](README.md#select-the-sad-mode-for-an-existing-standard-project).

## 3. Simpan sumber dan isi dokumen

Simpan atau tautkan dokumen referensi, misalnya BRD lama, PRD, catatan keputusan, atau dokumen arsitektur, melalui `docs/08-reference/` sesuai ketentuan proyek. Cantumkan sumber dan versi yang diketahui; dokumen sumber tidak otomatis menjadi dokumen kanonikal hanya karena disimpan di sana.

Untuk proyek existing, lakukan audit dan review sumber terlebih dahulu. Pertahankan format ID yang sudah digunakan proyek, misalnya `BR-01` atau `F-A01`. Jangan mengganti ID, menyimpulkan hubungan antarrequirement, atau mengisi fakta yang belum diverifikasi hanya agar validasi lulus. Catat ketidakpastian sebagai `TBD` atau pertanyaan terbuka dan minta pemilik mengonfirmasi hubungan yang diusulkan.

Anda dapat meminta agent membantu, misalnya:

```text
Gunakan software-engineering-playbook untuk meninjau dokumen di docs/08-reference/.
Usulkan pemetaan BRD dan PRD ke dokumen kanonikal proyek ini. Pertahankan ID
existing, beri sumber untuk setiap usulan, tandai informasi yang belum pasti,
dan jangan menimpa sumber atau mengarang kebutuhan bisnis.
```

Saat menggunakan contoh permintaan tersebut, pastikan agent dapat mengakses dokumen dan toolkit. Tinjau usulannya bersama pemilik proyek, terutama sumber dan hubungan yang belum pasti. Pemetaan yang diusulkan agent bukan persetujuan pemilik; ikuti proses persetujuan proyek untuk perubahan substantif pada dokumen yang sudah disetujui.

## 4. Audit kelengkapan proyek

Jalankan audit dari salinan proyek:

```sh
python3 /tmp/playbook-contoh/.engineering/toolkit/playbook audit \
  --path /tmp/playbook-contoh
```

Audit memeriksa keberadaan artefak dan hal yang perlu review; audit tidak membuktikan bahwa isi dokumen benar atau evidence valid. Untuk proyek tanpa manifest, gunakan `python3 -m playbook audit --path /path/proyek --profile standard` dari repository toolkit. Exit code `1` menunjukkan file wajib yang hilang; `2` menunjukkan input, manifest, atau konfigurasi bermasalah.

## 5. Validasi isi dokumen

Sebagai contoh, validasi Implementation Plan pada proyek contoh:

```sh
python3 /tmp/playbook-contoh/.engineering/toolkit/playbook validate-artifact \
  --artifact implementation-plan \
  --standard-version 1 \
  --profile standard \
  --path /tmp/playbook-contoh/docs/03-delivery/plan.md
```

Lihat `standards/artifacts-v1.json` di dalam salinan toolkit untuk nama artefak, versi, standar, dan template yang tersedia. Anda juga dapat menjalankan `python3 -m playbook validate-artifact --help` dari repository toolkit.

Hasil berupa JSON:

- **FAIL**: ada kesalahan yang terdeteksi, seperti struktur atau field wajib yang salah; exit code `1`.
- **WARN**: ada hal yang perlu ditindaklanjuti, seperti `TBD` atau review/evidence yang belum diperiksa. Exit code bisa `0`; ini **bukan** persetujuan.
- **PASS**: hanya pemeriksaan deterministik yang dijalankan dan tidak menghasilkan temuan. Ini bukan pengganti review isi atau approval manusia.
- Exit code `2` berarti perintah, sumber, versi, atau konfigurasi tidak dapat digunakan; baca pesan error.

Field `semantic_review: NOT_RUN`, `human_approval: NOT_VERIFIED`, dan `release_authorized: false` menandakan batas hasil tersebut. Untuk SAD Standard, pilih mode dahulu; jika belum dipilih, pemeriksaan struktur dilaporkan `NOT_RUN` dan memerlukan review.

### Pemeriksaan hubungan BRD dan PRD

PRD v3 dapat memeriksa keberadaan ID pada tabel kebutuhan BRD kanonikal yang **dipilih secara eksplisit** dengan `--brd-source`. SRS v1 dapat memeriksa ID pada tabel Product Requirements PRD dengan `--prd-source`. Jika proyek punya format ID existing, pilih dan berikan konfigurasi `--id-formats` yang sesuai. Pemeriksaan ini tidak otomatis memetakan kebutuhan dan tidak membuktikan bahwa sumber berwenang, hubungan tepat, requirement lengkap, atau isi disetujui. Dokumen sumber lama yang strukturnya berbeda perlu diadaptasi melalui review; jangan menimpa sumbernya.

Contoh parameter, format ID, dan batas pemeriksaan dijelaskan dalam [panduan validasi teknis](skills/software-engineering-playbook/references/documentation-validation.md).

## 6. Gunakan dari Codex atau Claude Code

Buka terminal pada direktori proyek yang sudah menjalankan `share`, lalu mulai Codex atau Claude Code sesuai cara biasa. Bila sesi sudah berjalan saat skill ditambahkan, mulai sesi baru agar host dapat menemukan skill proyek. Jika host meminta izin akses atau perintah, tinjau izin yang diminta.

Contoh permintaan:

```text
Gunakan software-engineering-playbook untuk mengaudit proyek ini dengan profil
Standard. Tunjukkan file yang hilang, dokumen yang perlu review, dan hasil
validasi yang benar-benar dijalankan. Jangan mengubah file existing.
```

Anda juga dapat meminta agent membuat draft yang hilang atau mengusulkan perubahan dokumentasi. Saat meninjau hasilnya, periksa apakah agent menggunakan standar proyek, mempertahankan sumber existing, dan menyebutkan bagian yang belum diverifikasi. Tautan skill atau konfigurasi `enabled` saja tidak membuktikan bahwa skill eksternal terpasang atau berhasil dijalankan.

## 7. Review dan keputusan manusia

Tinjau draft, hasil validator, hubungan requirement, hasil tes, risiko, dan approval yang diperlukan bersama pemilik yang berwenang. `TBD`, hasil yang direncanakan, keberadaan file, atau status teks `approved` tidak otomatis membuktikan persetujuan atau eksekusi.

Untuk routing dan penilaian evidence keamanan, lihat [panduan Phase 2](toolkit-docs/phase-2-orchestration.md). Toolkit tidak memasang atau menjalankan toolkit eksternal secara otomatis dan tidak memasang enforcement CI atau mengotorisasi deployment produksi.
