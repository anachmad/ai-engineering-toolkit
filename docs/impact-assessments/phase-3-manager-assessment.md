# Phase 3 Toolkit Manager — assessment awal

Status: **draft untuk review; belum menyetujui instalasi atau perubahan sistem**.
Tanggal pemeriksaan: 2026-12-06 UTC.
Baseline diperiksa: commit `19f3f711cfa43a3aaae07cdd54be3117d6eefc85`; Phase 1 dan Phase 2 memiliki catatan sign-off. Review ini tidak mengulang seluruh acceptance dokumentasi atau membuktikan kompatibilitas host secara menyeluruh.

## Tujuan dan ruang lingkup

Sesuai [spesifikasi arsitektur](../../specifications/AI_Engineering_Toolkit_Architecture_Integration_Spec_v1.md), Manager v1 perlu merencanakan, memasang, memeriksa, mengunci dan menghapus integrasi dengan aman, termasuk penanganan kegagalan dan rollback. Phase 3 ditutup berdasarkan AC-08 sampai AC-11. Pengujian dua integrasi pertama adalah milestone; spesifikasi mengharapkan perluasan ke empat integrasi sebelum exit Phase 3.

Pemilik memilih **Superpowers dan GStack** untuk dua kandidat pertama. Pilihan ini menetapkan prioritas assessment, bukan menyetujui versi, instalasi, eksekusi installer, perubahan hooks, atau penggunaan akses global. Phase 4 CI/release dan Phase 5 update/support tetap terpisah.

## Yang sudah ada dan dapat digunakan kembali

| Komponen | Bukti dan manfaat | Batas yang harus dipertahankan |
| --- | --- | --- |
| Registry dan router | `standards/orchestration.yaml` dan `orchestration/core.py` menyimpan sumber, peran, status host, pin, hash dan aturan keamanan. | Konfigurasi enabled bukan bukti instalasi atau eksekusi; jangan membuat registry pesaing. |
| Status dan keamanan | `status()` membedakan file, installed, loadable, available, compatible dan executed; `tree_hash()` menolak symlink dalam tree. | Evidence, reviewer dan host invocation saat ini self-attested; hash saja tidak membuktikan publisher atau Git commit. |
| Shared project | `playbook share` menyalin toolkit dan adapter ke proyek, memeriksa konflik, dan menyimpan provenance hash. | Ini bukan installer vendor atau lockfile Manager; existing snapshots tidak otomatis diperbarui dan isi yang belum di-commit dapat ikut tersalin. |
| Kebijakan dan gate | `standards/orchestration.yaml`, standar dokumentasi, dan panduan Phase 2 sudah mendefinisikan batas kebijakan. | Manager tidak boleh melemahkan gate atau mengubah keputusan release; canonical project gates belum ditegakkan oleh CI di sini. |
| Tes dan adapter | `tests/test_phase21.py`, `tests/test_shared_project.py` dan `adapters/{codex,claude}/` menunjukkan pola tes dan dua adapter internal. | Tes fixture bukan bukti instalasi vendor atau kompatibilitas semua versi host/OS. |

Belum ditemukan paket `manager/` atau implementasi kontrak CLI Phase 3. Kekurangan utama: penemuan host yang aman; rencana perubahan; persetujuan yang terikat pada rencana; versi/commit terkunci yang diperiksa; catatan kepemilikan file; operasi transaksi, backup dan rollback; serta uninstall yang melindungi perubahan pengguna. Jangan menganggap `share` idempoten: ia sengaja berhenti bila tujuan sudah ada.

## Informasi awal kandidat eksternal

Pemeriksaan ini membaca dokumentasi resmi pada tanggal di atas, menggunakan halaman cabang yang dapat berubah; **belum ada commit immutable yang dipilih atau diverifikasi**, audit kode installer, review lisensi dependensi, atau uji instalasi. Klaim upstream bukan hasil uji lokal dan bukan persetujuan keamanan.

| Kandidat | Temuan awal dari sumber resmi | Konsekuensi desain dan review |
| --- | --- | --- |
| [Superpowers](https://github.com/obra/superpowers) | Upstream menyatakan lisensi [MIT](https://github.com/obra/superpowers/blob/main/LICENSE) dan menjelaskan instalasi yang berbeda untuk Claude Code dan Codex melalui mekanisme masing-masing. | Jangan mengasumsikan marketplace memungkinkan pin, scope proyek, rollback, atau invokasi noninteraktif yang sama pada kedua host. Periksa versi terpilih, lisensi/dependensi, hooks dan pembaruan per host. |
| [GStack](https://github.com/garrytan/gstack) | Lisensi repository [MIT](https://github.com/garrytan/gstack/blob/main/LICENSE). Dokumentasi upstream saat diperiksa menyebut metode host Claude dan Codex, serta dependensi seperti Git dan Bun. | Setup adalah kode executable dan dapat memiliki efek pada lokasi skill, hooks, dependensi dan jaringan. Dokumentasikan efek tepat dari commit yang akan dipilih; jangan menjalankan `setup` sebelum review dan persetujuan. |

Catatan perubahan: [daftar host GStack saat ini](https://github.com/garrytan/gstack/blob/main/docs/hosts.md) menyebut Codex CLI `full`, sedangkan spesifikasi 2026-10-31 menyebutnya eksperimental. Ini adalah klaim upstream yang dapat berubah, **bukan** hasil pengujian kompatibilitas proyek. [Dokumentasi instalasi GStack](https://github.com/garrytan/gstack/blob/main/docs/install.md) menyebut persyaratan dan perilaku setup yang perlu ditinjau untuk versi yang dipilih. Identifikasi MIT pada repository bukan kesimpulan kepatuhan lisensi untuk seluruh dependensi atau redistribusi.

## Risiko, gap dan keputusan

1. **Approval dan izin:** rancangan perlu membedakan menyetujui rencana, menjalankan installer, mengubah hooks/settings, dan meminta akses global. Approval tidak boleh dipalsukan dari field JSON yang diisi sendiri.
2. **Penemuan dan privasi:** `doctor` perlu membaca metadata minimum; jangan mencetak isi secret, token atau environment. Lokasi dan izin akses host harus jelas.
3. **Pin dan provenance:** cocokkan sumber dan commit yang dipilih dengan artefak yang benar; bedakan digest isi lokal, identitas sumber, dan pengujian host. Prosedur verifikasi publisher/signature masih perlu diputuskan.
4. **Kepemilikan dan rollback:** vendor installer mungkin mengubah lokasi atau file yang tidak dapat diinventarisasi dengan andal. Jika efek tidak dapat dibatasi atau dibalik, tandai `BLOCKED`/manual; jangan menjanjikan rollback penuh.
5. **Kompatibilitas:** versi dan kemampuan Codex/Claude berbeda. Linux tersedia pada mesin assessment; macOS dan Windows/WSL belum diuji untuk Manager.
6. **Konsistensi:** jangan mengubah approved Phase 1/2 behavior atau menggandakan aturan registry. Rancang hubungan lockfile Manager ↔ inventory router tanpa menyatakan host terverifikasi berdasarkan file saja.
7. **CI:** spesifikasi awal menyebut GitLab, sedangkan repo saat ini memakai GitHub. Pilihan enforcement aktual adalah keputusan Phase 4 dan tidak menjadi asumsi implementasi Manager.

## Bukti assessment

- Pemeriksaan file dan kode repository: tidak ada direktori `manager/`; `playbook share`, `orchestration/core.py`, registry, adapter, spesifikasi, dan sign-off Phase 2 dibaca.
- `python3 -m orchestration status --host codex` — tanpa inventory, status mengakui keterbatasan evidence; hasil ini bukan pemeriksaan independen terhadap seluruh instalasi pada mesin.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_phase21 tests.test_shared_project -q` — **16 tests passed** pada Linux / Python 3.14.4; ini tes komponen existing, bukan Manager v1.
- Dokumentasi upstream diperiksa secara read-only. Tidak ada toolkit yang diinstal, installer vendor yang dieksekusi, konfigurasi global yang diubah, atau file pilot yang dimodifikasi.
