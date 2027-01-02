# Phase 3 Toolkit Manager v1 — usulan rencana implementasi

Status: **project scope dan langkah awal `plan`/`doctor` baca-saja telah disetujui pemilik; milestone lain masih usulan dan bukan persetujuan instalasi**.
Rujukan: [assessment awal](../impact-assessments/phase-3-manager-assessment.md), spesifikasi arsitektur bagian 8, 13 dan 14, serta sign-off Phase 2.

## Hasil yang dituju

Manager memberikan cara yang dapat diaudit untuk merencanakan dan mengelola integrasi secara aman, sambil mempertahankan standar Playbook dan router sebagai sumber kebijakan. Integrasi pertama yang dipilih pemilik adalah **Superpowers dan GStack**. Dua integrasi tersebut adalah milestone pertama; penyelesaian Phase 3 menurut spesifikasi mencakup perluasan ke empat integrasi dan AC-08–AC-11.

## Pilihan desain yang direkomendasikan

- Mulai dari **project scope** dan mode baca-saja/dry-run. Scope global didukung hanya jika host dan provider benar-benar mendukungnya, setelah desainnya disetujui, dan setiap perubahan global tetap memerlukan izin eksplisit. Ini adalah urutan yang direkomendasikan, bukan perubahan permanen pada tujuan spesifikasi.
- Registry `standards/orchestration.yaml` tetap menjadi sumber kebijakan/capability; lockfile dan state Manager merekam versi, tindakan dan bukti untuk instalasi tertentu. Jangan menyalin aturan keamanan sebagai sumber kebenaran kedua.
- Provider adapter harus mendeklarasikan kemampuan dan efek yang didukung untuk setiap host dan versi. Jika instalasi/pinning/rollback tidak dapat dilakukan secara aman dan diverifikasi, hasilnya `BLOCKED` atau langkah manual yang perlu review, bukan klaim sukses.
- Tidak ada instalasi, akses global, perubahan hooks atau settings, maupun eksekusi installer vendor pada tahap assessment ini. Bukti approval, source dan host harus disampaikan secara jujur; identitas/signature independen belum diasumsikan tersedia.

## Milestone dan acceptance criteria

| Milestone | Hasil dan batas | Kriteria penerimaan |
| --- | --- | --- |
| M0 — keputusan & keamanan | Setujui kontrak state/lockfile versi 1, model kepemilikan, scope, batas file, backup dan persetujuan; inventarisasi efek dua provider pada commit yang dipilih. | Desain dan threat model ditinjau; tidak ada sumber/commit atau dependensi dianggap disetujui tanpa bukti; tidak ada instalasi otomatis. |
| M1 — `plan` dan `doctor` | CLI Python 3.11+ berbasis stdlib membaca registry, lingkungan yang diizinkan, state dan adapter. Tidak menulis global atau menjalankan vendor. | AC-08: dry-run mengungkap file/konflik, commands, jaringan, hooks, versi/scope dan status unknown; input tidak valid atau konflik tidak memicu mutasi. `doctor` membedakan terpasang, dapat dimuat, invocable, hook-trusted dan workflow-tested dengan sumber bukti. |
| M2 — lock dan verifikasi | Definisikan sumber, commit immutable, digest, host/scope, dependensi, bukti review dan versi schema. | Lockfile dapat diperiksa tanpa klaim identitas palsu; pin/digest/sumber yang tidak cocok atau bukti wajib hilang menghasilkan `BLOCKED`; tidak ada migrasi diam-diam. |
| M3 — transaksi instalasi aman | Untuk dua kandidat yang lulus review, implementasikan perencanaan, approval terikat rencana, backup, tindakan yang diizinkan, verifikasi dan catatan managed state. | AC-09: pengulangan dengan lock yang sama aman dan tidak merusak. AC-10: kegagalan parsial melaporkan komponen serta memulihkan file yang dikelola bila memungkinkan; jika tidak, laporkan sisa tindakan manual. Tidak ada auto-sudo atau installer tidak direview. |
| M4 — uninstall dan konflik | Hapus hanya konten yang tercatat dan hash-nya cocok; file yang berubah dan file unmanaged dipertahankan. | AC-11: tes file/hook/user modification, konflik, symlink dan crash; dry-run menunjukkan tindakan dan hasil aktual dapat diaudit. |
| M5 — verifikasi host & perluasan | Uji masing-masing provider/host pada lingkungan disposable, dengan versi, izin dan bukti yang dicatat; review dua integrasi berikutnya sebelum perluasan. | Hasil menyebut pass/partial/not-tested untuk setiap host dan provider; tidak menyatakan kompatibilitas dari keberadaan file. Keempat integrasi dan AC-08–AC-11 harus terpenuhi atau pengecualian disetujui secara eksplisit sebelum exit. |

## Strategi tes

Gunakan fixture provider lokal tanpa kode vendor untuk kasus normal dan gagal, termasuk target existing, partial copy, file dimodifikasi setelah rencana, hash mismatch, symlink/path traversal, offline, operasi berulang dan kegagalan rollback. Uji `plan` tidak mengubah filesystem yang dipindai. Uji native host dan instalasi provider yang sebenarnya hanya setelah sumber dan versi disetujui serta izin yang sesuai tersedia. Pertahankan semua tes Phase 1/2 dan dokumen existing.

## Keputusan yang masih perlu dibuat

1. Apakah project scope sebagai tahap pertama dan `plan`/`doctor` baca-saja sebagai implementasi awal disetujui?
2. Siapa yang berwenang menyetujui masing-masing provider, pin, installer, hooks, dan izin global, serta bagaimana keputusan itu direkam?
3. Bagaimana menangani provider yang hanya menawarkan marketplace auto-update atau efek file yang tidak dapat diinventarisasi untuk pin/rollback? Rekomendasi: laporkan manual/BLOCKED sampai kemampuan tersebut diverifikasi.
4. Apakah dua integrasi berikutnya adalah UI UX Pro Max dan Impeccable seperti spesifikasi awal? Penentuan tidak mengizinkan instalasi.
5. Kriteria host/OS apa yang harus lulus pada tiap milestone, termasuk ketersediaan macOS dan keputusan CI pada Phase 4?

Rencana ini belum mengubah implementasi, membuat lockfile, menginstal dependency, mengubah agent setting, atau mengeksekusi kode pihak ketiga. Setelah pemilik menyetujui lingkup awal, rinci kontrak CLI dan state sebelum menulis kode.
