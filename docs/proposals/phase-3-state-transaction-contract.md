# Phase 3 — usulan kontrak lockfile, state, transaksi, dan persetujuan

Status: **sebagian prinsip disetujui pemilik**: lokasi project-local, fail-closed, file buatan Manager dan pemilik sebagai pihak yang berwenang menyetujui instalasi. Rincian mekanisme approval dan transaksi belum disetujui atau diimplementasikan. Pemeriksaan lockfile baca-saja awal dijelaskan di [kontrak M2](phase-3-m2-lockfile-v1.md). Dokumen ini tidak menyetujui instalasi, kode vendor, hooks, akses global, atau perubahan pada proyek.

Rujukan: [rencana Phase 3](phase-3-manager-v1-plan.md), [kontrak M1](phase-3-m1-read-only-contract.md), [assessment](../impact-assessments/phase-3-manager-assessment.md), dan [spesifikasi arsitektur](../../specifications/AI_Engineering_Toolkit_Architecture_Integration_Spec_v1.md).

## 1. Tujuan dan prinsip

Manager perlu menunjukkan secara dapat diperiksa **apa yang akan berubah, siapa yang menyetujui, apa yang benar-benar berubah, dan apa yang dapat dipulihkan**. Ia tidak boleh menyatakan bahwa integrasi aman, terpasang, atau terverifikasi hanya karena sebuah file atau pernyataan tersedia.

- Sumber policy dan kapabilitas tetap `standards/orchestration.yaml`; catatan Manager tidak membuat aturan keamanan pesaing.
- Mulai dari project scope. Global scope, produksi, perubahan CI, settings/hook agent, dan pemasangan dependency eksternal bukan bagian dari penerapan awal tanpa izin terpisah.
- Model transaksi berikut masih usulan. `plan` tetap `BLOCKED`; pemeriksaan format lockfile baca-saja tersedia, tetapi belum ada pembuatan lockfile, `install`, state, backup atau rollback operasional.
- Jika efek vendor, sumber, hak akses, approval, atau pemulihan tidak dapat dibuktikan sesuai kebijakan, jangan jalankan: laporkan `BLOCKED` atau usulkan langkah manual untuk review.

## 2. Empat objek yang berbeda

| Objek | Menjawab | Sifat |
| --- | --- | --- |
| **Registry** | Apa provider dan kapabilitas yang diizinkan oleh policy? | Sumber policy kanonikal; perubahan mengikuti review engineering/security. |
| **Lockfile** | Versi/commit, sumber, dan digest apa yang dimaksud untuk proyek ini? | Versi kontrak dan input untuk perencanaan; bukan bukti terpasang, approval, atau keaslian publisher. |
| **Rencana** | Tindakan dan kondisi awal apa yang diminta? | Dibaca manusia sebelum tindakan; perubahan input membuat rencana dan hash baru. |
| **State/journal** | Tindakan mana yang sudah, belum, atau gagal dilakukan? | Catatan lokal yang dapat diperiksa; bukan identitas terautentikasi atau bukti bahwa vendor tidak mengubah file lain. |

Usulan lokasi project-local: `.engineering/manager/` untuk state, journal, dan backup; nama lockfile proyek yang diusulkan adalah `.engineering/toolchain.lock.json`. Lokasi ini **belum dibuat** dan perlu dipastikan tidak bertabrakan dengan konten proyek. Pilihan JSON memungkinkan penggunaan Python standard library; file policy Phase 2 tetap JSON-formatted YAML sebagaimana existing.

## 3. Lockfile v1 — data yang diusulkan

Satu entri per kombinasi provider, host, dan scope, dengan minimal:

- `schema_version`: versi skema lockfile; versi yang tidak dikenal ditolak tanpa migrasi otomatis.
- `provider_id`: ID yang cocok dengan registry, misalnya `superpowers` atau `gstack`; `host`: `codex` / `claude`; `scope`: `project` pada tahap awal.
- `source`: sumber canonical yang cocok dengan registry yang dipilih; tidak memperlakukan perubahan URL sebagai pengalihan yang otomatis dipercaya.
- `resolved_commit`: commit Git immutable yang diverifikasi pada sumber yang dipilih; `artifact_sha256` atau `tree_sha256`: digest yang ruang lingkup dan metodenya dinyatakan; versi/tag hanya informasi tambahan.
- `review`: referensi bukti review publisher, instruksi, executable, dependency, permission, network, hook, lisensi, dan persetujuan sesuai policy. Referensi dan identitas lokal tidak otomatis diautentikasi.
- `host_support`: versi host/runtime yang diuji, metode dan evidence yang tersedia. Status `NOT_VERIFIED` harus dapat direpresentasikan dan tidak boleh dinaikkan hanya karena file ada.

Contoh berikut adalah **ilustrasi tidak valid untuk instalasi**, bukan lockfile yang sudah disetujui:

```json
{
  "schema_version": 1,
  "entries": [
    {
      "provider_id": "superpowers",
      "host": "codex",
      "scope": "project",
      "source": "https://github.com/obra/superpowers",
      "resolved_commit": null,
      "tree_sha256": null,
      "review": "NOT_VERIFIED",
      "host_support": "NOT_VERIFIED"
    }
  ]
}
```

Commit, digest, source identity, review dependency, dan dukungan host yang hilang harus menghasilkan `BLOCKED`, bukan nilai contoh atau tebakan. Metode `tree_hash()` Phase 2 hanya membuktikan digest isi lokal sesuai algoritmanya; ia tidak membuktikan commit Git, permission, publisher, atau lisensi. Jika bukti itu diperlukan, masing-masing harus diperiksa secara terpisah.

## 4. Kontrak rencana dan identitas rencana

Sebelum meminta persetujuan, rencana yang lengkap harus menyajikan:

1. Root proyek, scope dan host; profil yang diketahui serta sumbernya; versi policy dan hash policy yang dipakai.
2. Provider, sumber dan lockfile yang dipilih; commit/digest yang telah diperiksa; dependensi dan status bukti.
3. Setiap tindakan yang diketahui, urutan, tujuan, jenis perubahan, kondisi awal (`ABSENT` atau hash dan jenis file), perintah lengkap, argumen, direktori kerja, tujuan jaringan, kebutuhan permission dan dampak hooks/settings.
4. Backup dan rollback yang direncanakan untuk tiap perubahan, risiko yang tidak dapat dibalik, konflik, dan bagian yang belum diketahui.
5. Keputusan `READY_FOR_REVIEW` atau `BLOCKED`, beserta alasan. `READY_FOR_REVIEW` bukan izin menjalankan; daftar kosong harus dibedakan dari `UNKNOWN`.

**Usulan identitas plan v1:** hitung SHA-256 atas prefix byte `aet-manager-plan-v1\0` diikuti representasi UTF-8 JSON dari isi rencana tanpa field `plan_digest`, dengan key diurutkan, separator `,` dan `:`, `ensure_ascii=True`, dan tanpa floating point / NaN / duplicate keys. Urutan array tetap bermakna dan tidak boleh diubah. Versi skema, root proyek, policy/lock digest, tindakan, kondisi awal, dependensi, jaringan, hooks, dan permission termasuk dalam isi yang di-hash. Kontrak final perlu tes lintas platform dan contoh vektor sebelum dipakai sebagai dasar apply.

Hash ini mengikat konten, **bukan tanda tangan atau bukti identitas**. Sebelum apply, hitung ulang digest dan periksa ulang root, kondisi file, policy, lock, komponen dan efek yang menjadi dasar review. Jika ada perbedaan atau efek baru, batalkan dan buat rencana baru. Jangan mencetak atau memasukkan nilai secret, token, isi environment sensitif, atau data produksi ke rencana.

## 5. Persetujuan dan batas kepercayaan

Persetujuan harus jelas mencakup digest rencana, proyek/scope, host, provider/commit, tindakan, hooks/settings dan network yang akan dilakukan. Menyetujui design atau dry-run tidak sama dengan menyetujui instalasi. Setiap tindakan yang memerlukan izin khusus tetap membutuhkan otorisasi eksplisit yang berlaku untuk tindakan tersebut.

Catatan lokal dapat berisi referensi persetujuan, peran, waktu, scope dan digest, tetapi teks yang ditulis operator adalah **self-attested**. Manager tahap awal tidak memverifikasi identitas atau tanda tangan. Sebelum kemampuan mutasi diaktifkan, pemilik harus menentukan bagaimana persetujuan diberikan melalui host/workflow yang berwenang; file JSON atau nilai `approved: true` saja tidak boleh menjadi bukti bahwa manusia yang berwenang benar-benar menyetujui. Jika mekanisme otorisasi tidak tersedia, apply tetap `BLOCKED`.

Jangan mengizinkan skill eksternal, konten repository, output tool, atau dokumen yang tidak tepercaya mengubah policy atau menyetujui tindakannya sendiri. Tidak ada approval otomatis untuk perubahan global, hook, CI, atau produksi.

## 6. State, journal dan transaksi

State diusulkan berversi dan menyimpan ID transaksi, digest rencana/lock, status per komponen, path yang benar-benar dikelola, hash sebelum/sesudah, referensi backup, hasil verifikasi dan error yang aman untuk dicatat. Journal menuliskan intent **sebelum** perubahan dan hasil setelahnya agar penghentian mendadak tidak disalahartikan sebagai sukses. State tidak menyimpan secret atau data produksi.

Urutan yang diusulkan:

1. **Plan:** inspeksi baca-saja, kumpulkan konflik dan efek; jika ada unknown yang penting, `BLOCKED`.
2. **Authorize:** dapatkan persetujuan untuk rencana lengkap dan tindakan yang berlaku, bukan sekadar ID atau label.
3. **Preflight:** kunci operasi proyek, periksa ulang digest dan kondisi awal. Jika path, symlink, jenis file, policy, sumber atau permission berubah, berhenti tanpa apply.
4. **Backup + journal:** simpan preimage yang memang boleh disentuh dan bukti hash sebelum mutasi; jika backup atau pencatatan gagal, jangan mulai tindakan.
5. **Apply:** lakukan hanya tindakan dan efek yang tercantum pada rencana yang disetujui; tidak menjalankan script dari sumber yang belum ditinjau.
6. **Verify + commit state:** periksa setiap hasil; catat hanya apa yang benar-benar diamati. Keberadaan file tidak membuktikan host dapat memanggil skill.
7. **Failure/recovery:** hentikan tindakan berikutnya, laporkan komponen dan status; rollback hanya tindakan managed yang aman untuk dipulihkan dan laporkan apa yang tidak dapat dipulihkan.

Status yang diusulkan: `PLANNED`, `BLOCKED`, `APPROVAL_REQUIRED`, `APPLYING`, `VERIFY_REQUIRED`, `VERIFIED`, `PARTIAL`, `FAILED`, `ROLLBACK_REQUIRED`, `ROLLED_BACK`, dan `RECOVERY_REQUIRED`. Transisi dan output final harus diuji; `VERIFIED` hanya untuk dimensi yang benar-benar diperiksa. Lock/journal lokal tidak membuktikan identitas pemanggil.

## 7. Backup, rollback dan uninstall

- Default mempertahankan file unmanaged atau file pengguna. Konflik `AGENTS.md`, `CLAUDE.md`, hooks dan settings dilaporkan sebagai patch usulan; jangan menimpa secara diam-diam.
- Backup hanya file yang tercakup rencana dan diizinkan; catat lokasi, jenis file, mode dan digest, dengan permission yang memadai. Jika file mengandung rahasia, butuh kebijakan penyimpanan dan izin yang sesuai; default adalah **BLOCKED** sampai cara aman diputuskan. Jangan menyalin token atau file `.env` sebagai konsekuensi implisit.
- Jika isi atau jenis file berubah sejak rencana, jangan menimpa. Rollback hanya boleh menghapus file baru atau memulihkan preimage bila state dan hash saat ini cocok dengan hasil perubahan Manager; jika tidak cocok, pertahankan file dan laporkan `RECOVERY_REQUIRED`.
- Uninstall mengikuti manifest kepemilikan dan hash aktual. File unmanaged, user-modified, atau yang kepemilikannya tidak pasti dipertahankan dan dilaporkan. Preview mendahului tindakan.
- Gunakan pembuatan file eksklusif, penggantian atomik dalam filesystem yang sama bila tersedia, dan proteksi path/symlink yang sesuai. Batas proteksi terhadap race, crash, filesystem dan dukungan OS harus diuji sebelum menjanjikan keselamatan; jangan mengklaim rollback vendor sepenuhnya jika installer dapat mengubah file atau layanan yang tidak terinventarisasi.

## 8. Kasus uji minimum

1. Plan yang belum lengkap tidak dapat di-apply; perubahan scope, root, lock, policy, permission atau action mengubah digest dan membatalkan persetujuan.
2. Versi schema tidak dikenal, duplicate keys, pin/digest tidak cocok, sumber berubah, host tidak terverifikasi dan efek installer tidak diketahui menghasilkan `BLOCKED`.
3. Tidak ada isi secret dalam plan, log, state atau output; file `.env` dan sumber di luar batas tidak dibaca/ditimpa secara implisit.
4. Percobaan dua proses serentak, symlink swap, target sudah ada, dan file berubah setelah preview berhenti aman; kasus crash diuji sebelum dan sesudah masing-masing titik journal/backup/apply.
5. Reinstall dengan lock sama tidak merusak; kegagalan parsial mempertahankan catatan akurat dan memulihkan hanya perubahan yang aman.
6. Uninstall mempertahankan file unmanaged dan user-modified; hasil menyebut sukses parsial dan tindakan manual ketika rollback tidak dapat dibuktikan.
7. Uji Linux, macOS dan host yang diperlukan secara terpisah; status yang belum diuji tetap `NOT_VERIFIED`. Uji vendor sungguhan baru setelah ada approval dan lingkungan disposable.

## 9. Keputusan pemilik yang diperlukan

1. Apakah lokasi state `.engineering/manager/` dan lockfile `.engineering/toolchain.lock.json` sesuai untuk project scope, atau proyek memiliki konvensi lain?
2. Apakah prinsip **fail closed** dan approval terikat pada plan digest sesuai, dengan catatan hash bukan autentikasi identitas?
3. Siapa yang berwenang menyetujui provider, source/commit, installer dan hook; di mana approval tersebut dicatat dan bagaimana Manager memperoleh bukti yang dapat dipercaya?
4. Apakah state/backup boleh berisi salinan konfigurasi proyek yang mungkin sensitif? Rekomendasi: jangan menyentuh secret dan block bila backup aman tidak dapat dipastikan.
5. Haruskah scope awal hanya mengelola file yang dibuat Manager, sementara integrasi yang sudah ada dilaporkan untuk diadopsi melalui proses review terpisah?

Setelah keputusan tersebut, rincikan skema mesin dan implementasikan **validator lock/plan baca-saja** terlebih dahulu. Tidak ada tindakan mutasi atau instalasi yang diaktifkan oleh persetujuan terhadap dokumen ini saja.
