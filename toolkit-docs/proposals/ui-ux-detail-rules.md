# Usulan aturan rinci UI/UX Specification

Status: **Aturan rinci dan integrasi scaffold disetujui pengguna dan diimplementasikan sebagai UI/UX v1.** Isi berikut mempertahankan catatan usulan untuk jejak keputusan.

## Metadata

Usulan tabel `Field | Value`:

| Field | Aturan yang diusulkan |
| --- | --- |
| Title | Nama dokumen; `TBD` bila belum diketahui. |
| Version | Versi dokumen, tidak otomatis sama dengan versi produk. |
| Status | `draft`, `in-review`, `approved`, `deprecated`, atau `TBD`; nilai ini bukan bukti approval. |
| Owner | Penanggung jawab dokumen atau peran; `TBD` bila belum diketahui. |
| Date | Tanggal dokumen `YYYY-MM-DD` yang valid, atau `TBD`. |

## Isi dan tabel yang diusulkan

Setiap bagian memuat informasi yang diketahui, `TBD`, atau `Not applicable — alasan` bila memang tidak berlaku. Alasan memerlukan review manusia. Hindari informasi pribadi nyata, kredensial dan data produksi pada contoh.

**UX Objectives; Users & Context; Information Architecture; Navigation & Flows:** jelaskan informasi yang diketahui atau rujuk sumbernya. Bedakan riset yang sudah dilakukan dari asumsi dan pekerjaan yang direncanakan; jangan membuat persona atau hasil riset fiktif.

**Screen Inventory:** gunakan tabel berikut untuk tampilan yang relevan; pertahankan nama atau ID yang sudah digunakan proyek. Jika desain berwenang sudah menyimpan inventaris, boleh gunakan `Inventory reference: <sumber>` sebagai alternatif tabel. Sumber perlu menunjukkan versi/status bila diketahui; isi sumber eksternal tidak otomatis diverifikasi.

| Screen / existing ID | Purpose | User / role | Source / status |
| --- | --- | --- | --- |
| TBD | TBD | TBD | TBD |

**Component & Design System:** rujuk sistem desain atau komponen yang berwenang bila tersedia; tandai usulan dan sumber yang belum ditentukan. Jangan menduplikasi katalog komponen yang sudah dipelihara di tempat lain.

**States & Interactions:** catat keadaan dan interaksi yang relevan untuk alur proyek; keadaan seperti loading, kosong, sukses, kesalahan, atau akses ditolak merupakan contoh, bukan kewajiban untuk setiap layar. Gunakan uraian atau rujukan ke desain yang ada.

**Accessibility & Responsiveness:** catat kebutuhan dan perangkat yang memang berlaku beserta sumber dan statusnya. Jangan mengklaim standar tertentu sudah terpenuhi tanpa bukti; jangan menetapkan target atau mengarang hasil pengujian.

**Usability Acceptance:** gunakan tabel berikut untuk menghubungkan kebutuhan dan cara verifikasinya:

| Requirement / source | Flow or screen | Acceptance criterion | Verification / evidence status |
| --- | --- | --- | --- |
| TBD | TBD | TBD | TBD |

Sumber requirement dapat berupa ID atau rujukan existing; jangan mewajibkan format ID baru. Rencana pengujian bukan bukti pengujian telah dilaksanakan. Kriteria dan status yang belum diketahui tetap `TBD`.

## Validasi dan batas yang diusulkan

| Kondisi | Hasil | Batas |
| --- | --- | --- |
| Heading hilang, berganti nama atau tidak berurutan; field wajib kosong; tabel wajib hilang atau salah | ERROR | Alternatif inventaris layar dapat digunakan sesuai format yang disepakati. |
| Metadata status atau tanggal tidak valid; `Not applicable` tanpa alasan | ERROR | Kebenaran dan kecukupan alasan tetap memerlukan review. |
| `TBD` atau sumber yang belum diperiksa | WARN / NOT VERIFIED | Tidak membuktikan persetujuan atau hasil uji. |
| Rujukan lokal yang secara eksplisit dipilih untuk diperiksa tidak ditemukan | ERROR | Pemeriksaan hanya atas keberadaan file dan dibatasi ke project root; bukan validitas atau otoritas isinya. |
| URL dan format sumber yang tidak didukung | WARN / NOT VERIFIED | Tidak melakukan akses jaringan. |
| Desain, aksesibilitas, implementasi, usability test, semantic review, approval | NOT VERIFIED | Memerlukan evidence dan review terpisah. |

Validator tidak memaksakan pola ID baru atau mengklaim traceability lintas dokumen yang belum diperiksa. Detail sintaks rujukan lokal akan didokumentasikan bersama implementasi sebelum digunakan.

## Hubungan dengan scaffold

**Kondisi saat ini:** `init --ui` dan `set-ui --ui yes --apply` membuat `docs/01-requirements/ui-ux.md` dengan template generik dan prompt singkat; keduanya mempertahankan file yang sudah ada. Akibatnya, dokumen baru yang dihasilkan belum mengikuti sepuluh heading yang telah disetujui.

**Usulan:** setelah template dan validator disetujui, gunakan satu template kanonikal UI/UX untuk kedua jalur pembuatan tersebut. Tetap buat hanya ketika UI dinyatakan berlaku; jangan menimpa atau memigrasikan dokumen existing secara otomatis. `set-ui` tetap membutuhkan preview, hash, dan `--apply`. Tambahkan tes untuk kedua jalur, seluruh profil, dan pelestarian file existing. Perubahan tidak mengubah aturan applicability atau dokumen lain.

## Keputusan yang telah disetujui

1. Apakah lima metadata field dan aturan isi per bagian di atas sesuai?
2. Apakah inventaris layar boleh berupa tabel lokal **atau** rujukan ke sumber berwenang, dan apakah tabel Usability Acceptance sesuai?
3. Apakah batas ERROR/WARN/NOT VERIFIED tersebut sesuai?
4. Apakah scaffold baru boleh menggunakan template kanonikal untuk kedua jalur, dengan file existing tetap dipertahankan?
