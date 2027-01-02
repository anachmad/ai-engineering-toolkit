# Phase 3 M1 — kontrak awal plan dan doctor

Status: implementasi bertahap untuk lingkup project dan inspeksi baca-saja yang disetujui pemilik; bukan approval instalasi atau penutupan Phase 3.

## Tujuan dan batas

Tambahkan `python3 -B -m manager plan` dan `python3 -B -m manager doctor`. Gunakan Python 3.11+ dan registry `standards/orchestration.yaml` yang dipakai router, tanpa menduplikasi standar dan tanpa instalasi, network, subprocess vendor, lockfile, pembacaan secret, perubahan proyek atau agent settings. `--scope` hanya menerima `project`; proyek harus berupa direktori existing. Kandidat awal: `superpowers` dan `gstack`. Tidak menentukan host-specific install path, command, hook, atau pin yang belum direview.

Perintah menerima `--path`, `--agent codex,claude` (satu atau kedua host), dan `--profile lean|standard|business-critical`; `--scope project` adalah default. Keluaran JSON versioned memuat proyek, scope, profile, host terpilih, observasi project-local `.engineering/toolkit`, `.agents/skills`, `.claude/skills`, dan daftar kandidat dari registry. Symlink pada lokasi observasi dilaporkan tanpa diikuti. Tidak membaca isi direktori skill atau file rahasia. Input invalid menghasilkan exit 2 tanpa mutasi.

`doctor` memisahkan status konfigurasi dari `installed`, `loadable`, `invocable`, `hook_trusted`, `workflow_tested`, dan `compatibility`, yang tetap `NOT_VERIFIED` tanpa bukti host. Keberadaan lokasi umum adalah observasi filesystem, bukan bukti instalasi skill. Tidak ada probe host aktif. Exit 0 berarti diagnosis selesai, bukan semua komponen berfungsi.

`plan` memberi `BLOCKED` dan exit 1 karena installer, pin, target file, hooks dan akses jaringan belum disetujui atau dipastikan. Keluaran memuat daftar tindakan, command, perubahan file, network dan hook sebagai `NOT_VERIFIED` dengan daftar kosong; daftar kosong bukan klaim bahwa dampak tersebut tidak ada. Konflik symlink dan kebutuhan pemeriksaan ditampilkan. Tidak ada rencana yang dapat digunakan sebagai approval atau di-apply. M1 belum memenuhi AC-08 secara penuh selama efek provider belum diverifikasi.

## Penerimaan tahap ini

- `plan` dan `doctor` bisa dijalankan non-interaktif pada direktori sementara dan membaca registry asli tanpa mengubahnya.
- Pilihan host/profil valid dilaporkan; host, scope, profil, direktori, dan komponen tidak valid ditolak.
- File existing dan symlink tidak diubah; symlink lokasi inspeksi tidak diikuti; isi secret tidak dibaca atau dicetak.
- Hasil tidak mengklaim instalasi, host invocation, approval, pin, hook safety, atau rencana perubahan lengkap yang belum diverifikasi.
- Tes positif/negatif dan regresi Phase 1/2 lulus. Instalasi vendor, state, rollback, uninstall, global scope dan Phase 3 exit tetap pekerjaan berikutnya.

## Contoh dan status implementasi

Dari checkout toolkit:

```sh
python3 -B -m manager doctor --path /path/to/project --agent codex,claude --profile standard
python3 -B -m manager plan --path /path/to/project --agent codex,claude --profile standard
```

CLI tahap awal ini hanya ada pada checkout toolkit, belum disertakan dalam `playbook share`. `plan` adalah diagnosis rencana yang belum lengkap dan tetap BLOCKED, bukan AC-08 yang selesai atau izin instalasi. Tidak ada file state atau lock yang dibuat. Pemilik tetap perlu menyetujui model transaksi, versi dan integrasi sebelum langkah mutasi diimplementasikan.
