# Assignment Data Pipeline — Automobile Dataset

## Deskripsi Dataset

Dataset otomotif berisi spesifikasi dan harga mobil: merek, tipe bodi,
mesin, konsumsi bahan bakar, horsepower, harga, dan tanggal transaksi.
Dataset mentah yang dipakai adalah `automobileEDA_dirty_training.csv`
(205 baris, 30 kolom), berasal dari `Dataset_Sesi_3.zip` yang diberikan
mentor pada sesi Data Engineering. Dataset mentah tidak diubah; hasil
pengolahan disimpan sebagai file baru.

## Struktur Folder

```
data-pipeline-assignment/
├── data/
│   ├── raw/
│   │   └── automobileEDA_dirty_training.csv
│   └── processed/
│       └── automobileEDA_processed.csv
├── src/
│   └── pipeline.py
├── documentation/
│   └── data-flow-diagram.png
├── README.md
└── requirements.txt
```

## Kondisi Awal & Permasalahan yang Ditemukan

Hasil inspeksi awal (205 baris × 30 kolom):

- **Missing values** sebanyak 17 sel di 7 kolom: `stroke` (4),
  `horsepower` (3), `price` (3), `transaction_date` (2), `make` (2),
  `num-of-doors` (2), dan `horsepower-binned` (1).
- **Duplicate records** sebanyak 4 baris yang sama persis.
- **Penulisan kategori tidak konsisten**, misalnya `ALFA-ROMERO` vs
  `alfa-romero`, `SEDAN`/`Sedan`/`sedan`, `AWD`/`RWD`, dan
  `MPFI`/`Mpfi`/`mpfi`. Akibatnya kolom `make` terbaca punya 27 nilai
  unik, padahal sebagian hanya beda kapitalisasi.
- **Format tanggal campur** dalam satu kolom `transaction_date`:
  `2025-01-01`, `02/01/2025`, `01-03-2025`, dan `04-Jan-2025`.

## Data Cleaning

| Masalah | Kolom | Metode | Alasan |
|---|---|---|---|
| Baris duplikat | semua | `drop_duplicates()` | Baris yang sama persis tidak menambah informasi dan dapat membiaskan analisis. |
| Kategori tidak konsisten | semua kolom teks | huruf kecil + hapus spasi tepi (`strip`, `lower`) | `SEDAN` dan `sedan` adalah kategori yang sama; penyeragaman membuat pengelompokan akurat. |
| Format tanggal campur | `transaction_date` | parse format ISO (`%Y-%m-%d`) terlebih dahulu, sisanya format campuran dengan `dayfirst=True` | Jika semua tanggal diparse `dayfirst`, tanggal ISO yang sudah benar ikut tertukar (mis. `2025-01-05` menjadi `2025-05-01`). |
| Missing numerik | `stroke`, `horsepower`, `price` | isi median kolom | Median tahan terhadap outlier, dan baris tersebut masih memiliki data lain yang berguna sehingga tidak perlu dibuang. |
| Missing kategorikal | `make`, `num-of-doors`, `horsepower-binned` | isi modus (nilai terbanyak) | Modus adalah tebakan paling masuk akal untuk data kategori. |
| Missing tanggal | `transaction_date` | isi modus tanggal | Tanggal tidak dapat ditebak dari kolom lain; modus menjaga dataset final bebas nilai kosong. |

Hasil cleaning: jumlah data **205 → 201 baris** (4 duplikat dihapus),
missing values **17 → 0**.

## Data Transformation

| Kolom | Metode | Alasan pemilihan | Sebelum | Sesudah |
|---|---|---|---|---|
| `price` | Min-Max Scaling ke kolom baru `price_scaled` | Skala harga (ribuan) jauh lebih besar dari kolom numerik lain sehingga dapat mendominasi pemodelan; normalisasi membuatnya sebanding pada rentang 0–1. | 13495 | 0.208 |
| `aspiration` | One-hot encoding (`aspiration_std`, `aspiration_turbo`) | Kategori `std`/`turbo` tidak berurutan, jadi tidak boleh diberi urutan angka. | std | aspiration_std = 1, aspiration_turbo = 0 |
| `horsepower-binned` | Ordinal encoding ke kolom baru `horsepower-binned_encoded` | Kategori `low`/`medium`/`high` memang bertingkat, urutannya dipertahankan sebagai 0/1/2. | medium | 1 |

Contoh perbandingan nilai sebelum dan sesudah transformasi:

| price | price_scaled | aspiration | aspiration_std | aspiration_turbo | horsepower-binned | horsepower-binned_encoded |
|---|---|---|---|---|---|---|
| 13495 | 0.208 | std | 1 | 0 | medium | 1 |
| 16500 | 0.283 | std | 1 | 0 | medium | 1 |
| 13950 | 0.219 | std | 1 | 0 | medium | 1 |
| 17450 | 0.306 | std | 1 | 0 | medium | 1 |

## Cara Menginstal Dependency

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Cara Menjalankan Pipeline

```bash
python3 src/pipeline.py
```

Satu kali eksekusi menjalankan seluruh alur dari dataset mentah sampai
dataset hasil tersimpan.

## Alur ETL

- **Extract** — membaca `data/raw/automobileEDA_dirty_training.csv`
  dengan Pandas (`load_data`).
- **Transform** — memeriksa kondisi awal (`inspect_data`), membersihkan
  data (`clean_data`), lalu melakukan normalisasi dan encoding
  (`transform_data`).
- **Load** — menyimpan hasil ke
  `data/processed/automobileEDA_processed.csv` (`save_data`).

Diagram alurnya ada di `documentation/data-flow-diagram.png`.

## Hasil Akhir

- Jumlah data sebelum diproses: **205 baris, 30 kolom**.
- Jumlah data sesudah diproses: **201 baris, 33 kolom** (bertambah
  `price_scaled`, `aspiration_std`, `aspiration_turbo`, dan
  `horsepower-binned_encoded`; kolom `aspiration` tergantikan hasil
  one-hot).
- Missing values: **17 → 0**, duplikat terhapus: **4 baris**.
- Lokasi processed dataset: `data/processed/automobileEDA_processed.csv`,
  dihasilkan otomatis oleh `pipeline.py`, bukan disalin dari dataset
  bersih yang diberikan mentor.
