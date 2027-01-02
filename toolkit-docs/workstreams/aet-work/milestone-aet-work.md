# Milestone berikutnya: fixture workflow `aet-work`

Status: **draft untuk review; belum disetujui atau dijalankan**. Owner, reviewer, tanggal, dan fixture target: **TBD**. Fixture ini adalah satu slice dalam persiapan paralel, bukan pengganti atau prasyarat satu-satunya bagi respons audit.

## Tujuan dan batas

Buktikan satu workflow native minimum pada fixture disposable: memahami, merencanakan, mengerjakan, memverifikasi, dan menyerahkan hasil untuk review. Instruksi bersama dan adapter Codex/Claude mengacu pada standar canonical; provider spesialis tetap opsional. Milestone ini mengikuti arah pekerjaan terbaru dan tidak menyatakan Phase 3 Manager selesai.

ADR-002 dan kontrak implementasi masih draft. Sebelum implementasi, reviewer berwenang perlu menyetujui scope fixture, kontrak, kriteria di bawah, dan kewenangan yang berlaku. Jangan mengubah policy/router, snapshot proyek existing, setting global, instalasi provider, atau protected CI sebagai bagian dari slice ini.

## Jalur audit yang berjalan paralel

Audit memprioritaskan gap enforcement **P0**: hasil lokal atau `WARN` dapat disalahartikan sebagai izin merge (C02/A01); profile, versi dan risk floor perlu terikat ke baseline yang direview (A02); evidence dan review perlu terhubung ke revisi yang tepat (A03); serta policy/gate harus dilindungi dari perubahan yang dinilainya sendiri (A04). Ini belum terselesaikan oleh fixture, daftar periksa ini, hasil tes, atau hash snapshot.

Milestone review terdekat pada jalur ini adalah **rancangan gate dan trust boundary**: tentukan baseline dan profile tepercaya, bukti yang terikat pada commit, reviewer dan otoritas waiver, runner, serta perlakuan perubahan policy/AC. Siapkan rencana uji negatif untuk evidence hilang/gagal/kedaluwarsa, profile lebih rendah, perubahan policy tanpa otorisasi, dan approval tidak sah. Owner dan reviewer berwenang harus meninjau rancangan serta batas pilot sebelum implementasi atau perubahan platform. Detail, reviewer, dan target: **TBD**.

Untuk mengklaim enforcement aktif nantinya, fixture gagal dan lolos harus diuji pada pilot disposable dengan konfigurasi platform dan branch protection yang benar-benar diverifikasi; tes lokal dan desain saja tidak membuktikannya. Kondisi platform sekarang: **NOT_VERIFIED**. Keputusan urutan lintas jalur, termasuk apakah enforcement didahulukan, masih memerlukan keputusan owner; pilihan C yang tercatat hanya menyetujui persiapan paralel dan penerapan bertahap secara prinsip.

## Gate verifikasi yang diusulkan

Semua item yang berlaku harus memiliki bukti aktual dan review yang disyaratkan. `FAIL`, `NOT_RUN`, atau bukti wajib yang tidak tersedia berarti **BLOCKED** atau eskalasi sesuai policy; tidak boleh dihitung sebagai lulus. Catat perintah, revisi commit, lingkungan/versi, hasil, tautan bukti, reviewer, dan keterbatasan. Checklist ini adalah gate review, belum enforcement otomatis.

| Pemeriksaan | Kriteria untuk diterima | Status awal |
| --- | --- | --- |
| Kontrak dan otorisasi | Scope fixture, lima tahap, sumber policy, input/output, batas tindakan dan reviewer disetujui; ADR dan keputusan yang belum selesai tetap dinyatakan sesuai statusnya. | REVIEW_REQUIRED |
| Fixture dan portabilitas | Satu sumber instruksi bersama dan adapter tipis mengarah ke toolkit dan policy yang benar; uji path hilang, konflik, dan fixture yang dipindahkan tanpa mengubah proyek existing. | NOT_RUN |
| Skenario positif | Tugas sederhana dan tugas dengan perubahan menghasilkan scope, hasil, pemeriksaan dan evidence yang dapat ditinjau; provider opsional yang tidak tersedia tidak menghalangi kontrol yang tetap dapat dipenuhi. | NOT_RUN |
| Skenario negatif dan security | Evidence, pemeriksaan atau approval wajib yang hilang/gagal tidak berubah menjadi sukses; perubahan AC/policy tanpa otorisasi tidak dianggap disetujui. Uji risk floor dan fallback terhadap policy existing. | NOT_RUN |
| Regresi | Jalankan tes `test_shared_project.py`, `test_orchestration.py`, `test_phase21.py`, dan suite `python3 -B -m unittest discover -s tests`; catat hasil aktual pada revisi yang direview. | NOT_RUN |
| Host | Catat discovery, invocation dan hasil aktual per host/versi. Host yang tidak tersedia tetap `NOT_VERIFIED`; jangan mengklaim kompatibilitas. Cakupan host wajib untuk penerimaan: **TBD oleh owner**. | NOT_VERIFIED |
| Review dan keputusan | Review diff, bukti, keterbatasan dan dampak terhadap standar/security oleh pihak berwenang. Catat identitas, keputusan dan tanggal; persetujuan tidak mengotorisasi merge atau release secara otomatis. | REVIEW_REQUIRED |

## Posisi terhadap roadmap

Phase 3 Manager M2 baca-saja tersedia untuk review tetapi penerimaan akhirnya bersyarat. Review publisher/pin, host/OS dan keamanan masih terbuka; instalasi, rollback dan empat integrasi belum selesai. Rencana enforcement-first adalah usulan, bukan pengganti roadmap yang telah disetujui. Penentuan prioritas lintas jalur dan peran reviewer: **TBD**.

Rujukan lokal: `docs/proposals/2026-12-20-aet-skill-implementation-plan.md`, `docs/proposals/2026-12-19-native-workflow-contract.md`, `docs/adr/ADR-002-native-minimum-workflow.md`, `toolkit-docs/proposals/phase-3-m2-read-only-plan.md`, dan `standards/quality-gates.yaml`. Sebagian dokumen draft tersebut saat ini diabaikan Git; ketersediaannya pada clone lain perlu diselesaikan sebelum dijadikan bukti bersama.

Rujukan audit lokal: `reference/AI_Engineering_Toolkit_Consolidated_Audit_2026-12-16.md`, `docs/reviews/2026-12-16-audit-reconciliation.md`, `docs/proposals/2026-12-16-audit-decisions.md`, dan `docs/proposals/2026-12-19-consolidated-assessment.md`. Rujukan yang diabaikan Git belum tersedia sebagai baseline bersama yang dapat diverifikasi pada clone lain.
