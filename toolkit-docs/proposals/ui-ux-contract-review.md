# Usulan standar UI/UX Specification untuk review

Status: **Sepuluh heading, lokasi existing, dan aturan kondisional telah disetujui pengguna.** Field, template, validator, dan integrasi scaffold masih memerlukan review terpisah.

## Tujuan dan posisi

UI/UX Specification menjelaskan pengalaman yang dibutuhkan pengguna: tujuan, alur, layar, interaksi, aksesibilitas dan cara menilainya. PRD menjelaskan kebutuhan dan tujuan produk; UI/UX Specification merinci pengalaman yang relevan dan merujuk ke requirement yang menjadi sumbernya. Rancangan, perilaku yang sudah ada, dan hasil pengujian harus dibedakan.

## Sepuluh bagian yang diusulkan

Gunakan heading tingkat dua (`##`) dengan nama dan urutan berikut bila struktur ini disetujui:

| No. | Heading | Isi yang diharapkan |
| --- | --- | --- |
| 1 | Metadata | Identitas dokumen, versi, status, pemilik dan tanggal yang diketahui. |
| 2 | UX Objectives | Tujuan pengalaman pengguna dan hubungannya dengan kebutuhan produk atau bisnis. |
| 3 | Users & Context | Pengguna atau peran, konteks penggunaan dan kebutuhan yang diketahui. |
| 4 | Information Architecture | Pengelompokan informasi dan cara pengguna menemukan konten atau fungsi. |
| 5 | Navigation & Flows | Navigasi dan alur utama, termasuk titik awal dan hasil yang diharapkan. |
| 6 | Screen Inventory | Daftar layar atau tampilan yang relevan serta tujuan dan sumbernya. |
| 7 | Component & Design System | Komponen dan panduan desain yang relevan; rujuk sumber berwenang jika sudah tersedia. |
| 8 | States & Interactions | Interaksi dan keadaan yang relevan, seperti loading, kosong, sukses, kesalahan atau izin ditolak. |
| 9 | Accessibility & Responsiveness | Kebutuhan aksesibilitas dan adaptasi layar/perangkat yang berlaku, dengan sumber dan status bila diketahui. |
| 10 | Usability Acceptance | Kriteria penerimaan dan metode verifikasi yang relevan, sumber requirement dan bukti yang tersedia. |

## Usulan penerapan

- **Applicability:** profil Lean, Standard, dan Business Critical saat ini sudah mencatat `docs/01-requirements/ui-ux.md` sebagai artefak kondisional ketika proyek memiliki UI. Usulan ini mempertahankan aturan tersebut; tidak menyatakan semua proyek wajib memilikinya.
- **Lokasi:** pertahankan lokasi kanonikal existing `docs/01-requirements/ui-ux.md`; jangan pindahkan atau menimpa dokumen proyek yang sudah ada. Integrasi template dengan scaffold dan migrasi dokumen existing memerlukan rancangan serta penilaian terpisah.
- **Sumber dan desain existing:** rujuk PRD, design system, prototipe atau sumber lain yang ditetapkan proyek sebagai sumber berwenang. Hindari salinan yang bersaing; catat konflik untuk keputusan pemilik.
- **Informasi belum diketahui:** gunakan `TBD`. Jika bagian tidak berlaku, catat `Not applicable` beserta alasan untuk ditinjau manusia. Jangan mengarang persona, alur, target aksesibilitas, hasil uji, atau persetujuan.
- **Traceability:** pertahankan ID requirement atau layar yang sudah ada. Usulan ini tidak menetapkan format ID baru atau mengharuskan satu ID per layar; aturan rinci perlu disetujui terpisah.
- **Keamanan dan privasi:** hindari data produksi dan kredensial pada contoh. Jelaskan keadaan izin atau data sensitif hanya bila relevan dan berdasarkan sumber.
- **Skill eksternal:** UI UX Pro Max dan Impeccable dapat membantu desain atau kritik bila tersedia dan disetujui; hasilnya tetap mengikuti standar Playbook dan tidak otomatis menjadi bukti pengujian atau persetujuan manusia.

## Batas validasi yang diusulkan

Pemeriksaan deterministik dapat memeriksa struktur dan field yang nanti disepakati. Pemeriksaan struktur tidak membuktikan aksesibilitas, kualitas desain, kesesuaian implementasi, hasil uji pengguna, atau approval. Semantic review, pengujian yang relevan dan persetujuan manusia tetap terpisah.

## Keputusan untuk pemilik proyek

1. Sepuluh heading dan urutannya telah disetujui pengguna.
2. Lokasi existing dan aturan kondisional saat proyek memiliki UI telah disetujui pengguna.
3. [Aturan rinci dan integrasi scaffold](ui-ux-detail-rules.md) diajukan untuk review terpisah.

Setelah struktur disetujui, aturan metadata, tabel, referensi, penerimaan, validasi, dan hubungan dengan scaffold akan diajukan untuk review terpisah sebelum implementasi.
