# Phase 3 M2 — review implementasi baca-saja

Status: **implementasi M2 baca-saja untuk review; penerimaan akhir bersyarat**. Tidak ada izin instalasi atau klaim penyelesaian Phase 3. Sumber keputusan dan batas desain ada di [rencana M2](../proposals/phase-3-m2-read-only-plan.md) dan [kontrak lockfile](../proposals/phase-3-m2-lockfile-v1.md).

| Kriteria | Status | Bukti dan batas |
| --- | --- | --- |
| Lockfile berversi dan pemeriksaan deterministik | PASS untuk fixture lokal | `manager/lock.py`; `tests/test_manager_lock.py` memeriksa struktur, sumber registry, pin, duplicate key, versi dan input rusak. |
| Kecocokan isi dengan pin lockfile | PASS untuk fixture lokal | `check-locked-content` memilih provider/host secara tepat; `tests/test_manager_content.py` mencakup match, mismatch, entry hilang dan lockfile berubah. Hasil bukan bukti asal. |
| Bukti wajib tidak menaikkan keputusan | PASS untuk batas implementasi | Hasil selalu `BLOCKED`; review lokal `SELF_ATTESTED`, isi dan sumber tidak mengesahkan publisher, host atau instalasi. Pin riil dan review independen belum tersedia. |
| Integrasi dengan perilaku existing | PASS untuk tes lokal | Opsi `--check-lock` tersedia pada `plan`/`doctor`; tanpa opsi, tes memeriksa output lama. |
| Path, file berubah dan batas sumber daya | PARTIAL | Tes mencakup symlink, hardlink, traversal, file berubah, lock berubah dan batas ukuran/jumlah. Snapshot atomik, bind mount pada device sama, dan seluruh race bermusuhan belum terbukti aman; hasil tidak boleh dipakai sebagai dasar instalasi. |
| Perilaku baca-saja | PASS untuk fixture lokal | Tes memeriksa lockfile dan data contoh tetap; kode membatasi diri pada pembacaan file dan tidak memanggil vendor atau jaringan. Tidak membuktikan seluruh filesystem eksternal. |
| Portabilitas | NOT TESTED | Tes dijalankan di Linux. macOS, Windows/WSL, host Codex dan Claude Code untuk penggunaan Manager belum diuji. |
| Review provider dan commit sebenarnya | NOT TESTED | Superpowers dan GStack belum dipin, ditinjau, atau diinstal melalui Manager. Review publisher, efek installer, lisensi dan dependensi harus dibuktikan pada tahap berikutnya. |

## Hasil pengujian

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` — 194 tes lulus, exit 0.
- `git diff --check` — exit 0 untuk perubahan yang dilacak Git; file baru yang belum dilacak tidak diperiksa oleh perintah ini.
- `python3 -B -m manager --help` — exit 0 dan menampilkan kelima perintah Manager.

## Temuan dan risiko

- Pemeriksaan digest mengabaikan permission, metadata dan direktori kosong. Hash sama tidak membuktikan tree Git, publisher, atau keamanan instruksi.
- Operasi pada filesystem yang berubah bersamaan tidak memiliki snapshot atomik. Perlindungan path tidak membuktikan semua race dan bind mount dapat dihentikan; `BLOCKED` tetap wajib.
- `check-lock` dan `check-locked-content` memeriksa format dan nilai yang dinyatakan, bukan mengautentikasi identitas reviewer atau menyetujui instalasi.
- Pengguna harus secara eksplisit memilih direktori lokal yang akan dibaca dan menghindari direktori yang berisi secret; pembacaan adalah akses ke kontennya.
- `plan` belum menginventarisasi perubahan vendor, dependencies, hooks atau network; AC-08 Phase 3 masih parsial sebagaimana [review M1](phase-3-m1-read-only-review.md).
- Draft Filio pilot dan perubahan Phase 3 yang belum di-commit berada di working tree; perubahan tidak berhubungan tidak termasuk dalam review ini.

## Rekomendasi

Lakukan audit yang disiapkan pemilik sebelum menyetujui arah selanjutnya. Jangan mengaktifkan mutasi hanya berdasarkan hasil M2. Tentukan bukti asal dan identitas yang diperlukan, review pin dan efek masing-masing provider, serta lakukan pengujian host/OS dan review ancaman sebelum M3. Setiap instalasi atau perubahan global tetap memerlukan otorisasi yang sesuai.
