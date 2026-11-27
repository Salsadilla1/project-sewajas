# PROJECT SEWA JAS TANJUNGPINANG

Analisis tren dan prediksi jumlah penyewaan jas menggunakan **regresi linear** per kategori event pada **Sewa Jas Tanjungpinang**.

Project mata kuliah **Penambangan Data** — Program Studi Teknik Informatika, Fakultas Teknik dan Teknologi Kemaritiman, Universitas Maritim Raja Ali Haji (UMRAH).

## Latar Belakang

Sewa Jas Tanjungpinang mencatat transaksi secara manual, sehingga admin belum tahu apakah jumlah penyewaan sedang naik atau turun dan belum punya perkiraan untuk bulan berikutnya. Project ini mengolah data transaksi April–September 2026 (706 transaksi) menjadi:

- tren jumlah transaksi per event per bulan,
- prediksi jumlah transaksi bulan Oktober 2026,
- grafik untuk membantu persiapan stok dan promosi.

## Metode

Regresi linear sederhana:

- `x` = urutan bulan (April = 1, Mei = 2, ..., September = 6)
- `y` = jumlah transaksi per event pada bulan tersebut
- prediksi Oktober 2026 dihitung pada `x = 7`

Event dikelompokkan menjadi 4 kategori:

1. Pendidikan
2. Profesional dan Organisasi
3. Keluarga dan Perayaan
4. Kreatif

## Isi Repository

| Path | Keterangan |
|---|---|
| `SiapMining_2401020164/DATA_SIAP_MINING_4kelompok.xlsx` | Data siap mining: 706 transaksi, sheet `Log Preprocessing`, `Transaksi`, `Detail` |
| `SiapMining_2401020164/SiapMining_2401020164.py` | Script penyusunan data siap mining (membutuhkan `DATA_BERSIH.xlsx`) |
| `Algoritma regresi/regresi_sewajas.py` | Regresi linear per event + prediksi Oktober 2026 |
| `Algoritma regresi/HASIL_REGRESI.xlsx` | Hasil regresi: `Data Bulanan`, `Hasil Regresi`, `Grafik` |
| `Grafik/grafik_regresi_sewajas.py` | Membuat 6 grafik regresi dan menempelkannya ke file hasil |
| `Grafik/*.png` | Grafik transaksi per event, proporsi, regresi, residual, aktual vs prediksi, dan slope |
| `Diagram Batang/diagram_batang.py` | Diagram batang per bulan dan total per event |
| `Diagram Batang/*.png` | Hasil diagram batang |
| `Dasbor/` | Aplikasi web React + FastAPI untuk menampilkan hasil analisis secara interaktif |
| `Dasbor/dataset/DATA MENTAH/Mentah_2401020164.xlsx` | Data mentah: 822 baris transaksi (713 ID unik) dan 1.566 detail transaksi |
| `Dasbor/dataset/DATA BERSIH/SiapMining_2401020164.xlsx` | Data bersih: 706 transaksi siap analisis |
| `Dasbor/dataset/` | EDA dan hasil regresi harian (M1/B1/B2) |
| `PropPD_2401020164.pdf` | Proposal project |

## Cara Menjalankan

1. Install dependency:

   ```bash
   pip install -r requirements.txt
   ```

2. Hitung regresi:

   ```bash
   python "Algoritma regresi/regresi_sewajas.py"
   ```

3. Buat grafik dan tempel ke file hasil:

   ```bash
   python "Grafik/grafik_regresi_sewajas.py"
   ```

4. Buat diagram batang:

   ```bash
   python "Diagram Batang/diagram_batang.py"
   ```

Script bisa dijalankan dari folder mana saja karena path input/output mengikuti lokasi script.

## Dashboard (React + FastAPI)

Folder `Dasbor/` berisi aplikasi web untuk menampilkan hasil analisis secara interaktif. Regresi di aplikasi ini memakai data **harian** (183 hari, April–September 2026) dengan model M1 (hari ke), B1 (rata-rata training), dan B2 (hari sama minggu lalu), sesuai Bab V–VI laporan.

Cara menjalankan di Windows:

```powershell
cd Dasbor
.\start_app.bat
```

- Frontend: http://localhost:5173
- Dokumentasi API: http://localhost:8000/docs

Sumber data aplikasi ada di `Dasbor/dataset/` (data mentah, data bersih, EDA, dan hasil regresi).

## Hasil Regresi

| Event | Kemiringan (transaksi/bulan) | R² | p-value | Prediksi Okt 2026 |
|---|---:|---:|---:|---:|
| Pendidikan | 3,63 | 0,58 | 0,077 | 76 |
| Profesional dan Organisasi | 1,34 | 0,20 | 0,369 | 39 |
| Keluarga dan Perayaan | 5,31 | 0,55 | 0,091 | 31 |
| Kreatif | 4,57 | 0,74 | 0,028 | 25 |

Semua event menunjukkan arah **naik**. Setelah koreksi Holm, tidak ada event yang signifikan pada α = 0,05; nilai yang paling mendekati adalah Kreatif (p Holm = 0,111).

## Catatan

- Data mentah dan data bersih tersedia di `Dasbor/dataset/DATA MENTAH/` dan `Dasbor/dataset/DATA BERSIH/`.
- Script regresi harian untuk dashboard ada di `Dasbor/dataset/REGRESI/regresi_sewajas.py`.
- `SiapMining_2401020164.py` membutuhkan `DATA_BERSIH.xlsx`; file tersebut ada di `Dasbor/dataset/DATA BERSIH/`.
- Data final yang dipakai untuk regresi bulanan sudah tersedia di `DATA_SIAP_MINING_4kelompok.xlsx`, jadi hasil dan grafik tetap bisa dijalankan tanpa data mentah.

## Tim

| Nama | NIM |
|---|---|
| Salsadilla Frisca Anjani | 2401020164 |
| Aisyah Nazwa Ramadhani | 2401020136 |
| Nabiilah Rifa Musyifa | 2401020162 |
| Christine Simbolon | 2401020158 |
| Sholahudin Putra Akbar | 2401020137 |
