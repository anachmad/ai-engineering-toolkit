# Usulan aturan rinci standar dokumentasi pendukung

Status: **Aturan rinci disetujui pemilik dan diimplementasikan.** Struktur dan aturan metadata bersama telah disetujui. Tabel berikut menggunakan `TBD` untuk hal yang belum diketahui; rujuk sumber existing daripada menyalin data. Judul tabel adalah format usulan, bukan bukti bahwa pekerjaan telah dilakukan.

## Implementation Plan

- **Work Breakdown:** `Work / existing ID | Description | Requirement / source | Owner | Status`. Pertahankan ID issue/task yang sudah ada; tidak mewajibkan nomor baru.
- **Milestones & Sequencing:** `Milestone | Dependencies | Target / condition | Status`. Tanggal atau target yang belum disepakati tetap TBD.
- **Risks & Mitigations:** `Risk / source | Impact | Mitigation | Owner / status`.
- Definition of Done menghubungkan kriteria yang berlaku dengan sumber; rencana pengujian bukan bukti tes telah berjalan.

## Test Plan

- **Requirement Coverage:** `Requirement / source | Test / existing ID | Method | Expected evidence`.
- **Entry & Exit Criteria:** `Criterion | Source | Verification method | Decision owner`.
- Lingkungan dan data uji harus membedakan data sintetis dari data yang diizinkan; jangan membuat hasil, cakupan, atau persetujuan.

## Test Report

- **Results & Evidence:** `Test / existing ID | Result | Evidence / location | Execution date`. Result usulan: `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, `TBD`. `NOT_RUN` tidak sama dengan PASS; tanggal `YYYY-MM-DD` atau TBD.
- **Defects & Residual Risks:** `Finding / existing ID | Severity / priority | Status | Evidence / owner`.
- Sign-off Recommendation merupakan rekomendasi; persetujuan manusia tetap memerlukan catatan yang berwenang.

## Code Review

Gunakan butir coverage yang disetujui pada PR/MR yang sudah ada. Temuan sebaiknya mencatat `Finding / existing ID | Severity | Location | Resolution / evidence`; keputusan reviewer harus terpisah dari hasil validator. Tidak mewajibkan file tersendiri dan tidak mengklaim PR/MR telah diperiksa otomatis.

## Security Review

- **Security Controls:** `Requirement / asset | Control | Verification method | Evidence / status`.
- **Findings & Severity:** `Finding / existing ID | Severity | Status | Evidence / owner`.
- **Residual Risk & Approval:** rujuk keputusan risiko dan approver yang berwenang jika tersedia; catatan teks tidak mengautentikasi identitas. `NOT_RUN` dan self-attested tetap dinyatakan apa adanya. Tidak menggantikan gate S1–S5 atau policy Phase 2.

## Release Plan & Checklist

- **Readiness Checklist:** `Check | Required for release? | Evidence / status | Owner`.
- **Build & Artifact Versions:** `Artifact | Version / digest | Source | Evidence / status`.
- **Go/No-Go & Sign-off:** pisahkan rekomendasi dan approval berwenang. Rencana deployment, rollback, backup, migration, atau smoke test bukan bukti bahwa tindakan telah dilakukan; bagian yang tidak berlaku memerlukan alasan.

## Operations Runbook

- **Dependencies:** `Dependency | Purpose | Owner / source | Recovery reference`.
- **Monitoring & Alerts:** `Signal / alert | Meaning | Action / reference | Owner`.
- **Incident Troubleshooting:** `Symptom | Safe diagnostic steps / reference | Escalation | Verification`.
- Hindari kredensial, token dan data produksi di contoh; prosedur restore yang tertulis bukan bukti restore pernah diuji.

## Aturan validasi yang diusulkan

1. Heading, urutan, metadata, header/kolom tabel yang diwajibkan dan cell kosong dapat diperiksa deterministik; ketidaksesuaian menghasilkan FAIL.
2. `TBD`, alasan `Not applicable`, referensi yang tidak diperiksa dan review yang belum dilakukan menghasilkan WARN atau NOT_VERIFIED; alasan yang tidak tersedia adalah FAIL.
3. ID existing dipertahankan. Validator tidak mengklaim keunikan global, validitas tautan lintas sistem atau kebenaran isi evidence jika tidak diperiksa secara eksplisit.
4. Test Plan dan Test Report hanya menjadi dokumen terpisah bila dipilih proyek; `verification.md` existing tidak otomatis dipecah. Code Review tetap mengikuti PR/MR. Scaffold hanya berubah dengan persetujuan terpisah.
5. Eksekusi tes, keamanan, tanggal dan hasil riil, kecukupan evidence, identitas dan approval tetap memerlukan review atau pemeriksaan tambahan; validator struktur tidak mengotorisasi release.

## Keputusan untuk pemilik

Apakah tabel dan aturan di atas sesuai sebagai dasar validator rinci untuk tujuh jenis artefak? Anda dapat menyetujui keseluruhan, memberikan koreksi per artefak, atau memilih subset terlebih dahulu. Penerapan akan mempertahankan dokumen existing dan tidak mengubah applicability profil secara otomatis.
