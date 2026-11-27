# ML-Based Intrusion Detection pada UNSW-NB15 — Kelompok G3

Tugas Besar mata kuliah **Sistem Keamanan Cerdas (CII4K3)**, Telkom University.

Kelompok G3 membandingkan **Decision Tree (baseline)** dan **LightGBM** untuk mendeteksi serangan jaringan pada dataset UNSW-NB15, lalu menguji keduanya terhadap serangan yang tidak pernah dilihat saat training (**held-out: Backdoor**, simulasi zero-day).

- **Task A:** klasifikasi biner, benign vs attack (kolom `label`)
- **Task B:** klasifikasi multiclass, Normal + kategori serangan (kolom `attack_cat`)

## Anggota

| Peran | Nama |
|---|---|
| Data Lead | _[nama]_ |
| Pipeline Lead | M Naufal Ramadhan |
| Modelling Lead 1 (Decision Tree) | _[nama]_ |
| Modelling Lead 2 (LightGBM) | _[nama]_ |
| Evaluation & Report Lead | _[nama]_ |

## Isi repository

| File | Isi |
|---|---|
| `UAS_Sistem_Keamanan_Cerdas.ipynb` | Notebook utama: audit & cleaning data (Data Lead) dan pipeline preprocessing (Pipeline Lead) |
| `pipeline_g3.py` | Modul pipeline yang dipakai bersama: split, encoding, scaling, penanganan imbalance |

Dataset **tidak** disertakan di repository ini (lihat bagian Dataset).

## Alur pengerjaan

1. **Data cleaning:** hapus kolom `id`, hapus duplikat di train (67.601 baris), hapus Backdoor dari train. Test tidak diubah.
2. **Pipeline:** buang `stcpb`/`dtcpb` (nomor acak TCP), one-hot untuk `proto`/`service`/`state`, StandardScaler, split train/validation 80/20 stratified (seed 42).
3. **Imbalance:** dibandingkan tiga strategi, yaitu `none`, `class_weight`, dan `oversample`.
4. **Modelling & evaluasi:** tuning hanya di validation, model final dijalankan sekali di test, lalu analisis deteksi Backdoor.

Semua langkah preprocessing dibungkus dalam satu `Pipeline` (imbalanced-learn), sehingga encoder, scaler, dan oversampling hanya belajar dari data train.

## Cara menjalankan

Notebook dibuat untuk **Google Colab** dengan data di **Google Drive**.

1. Unduh `UNSW_NB15_training-set.csv` dan `UNSW_NB15_testing-set.csv` dari halaman resmi dataset (link di bawah).
2. Simpan di Google Drive dengan struktur berikut:
   ```
   MyDrive/
   └── Dataset UNSW Tubes SKC/
       ├── UNSW_NB15_training-set.csv
       ├── UNSW_NB15_testing-set.csv
       ├── Dataset setelah Data Cleaning untuk digunakan tahap pra pemrosesan, encoding dan scaling/
       └── Pipeline/
   ```
   Kalau folder ini dibagikan oleh orang lain, buat **pintasan** ke Drive Saya (jangan membuat folder baru dengan nama yang sama).
3. Buka notebook di Colab, lalu jalankan semua sel (Runtime → Run all).
   Jika struktur folder berbeda, sesuaikan `folder_dataset` di bagian Data Lead serta `DRIVE_FOLDER` di `pipeline_g3.py`.

Library utama: pandas, numpy, scikit-learn, imbalanced-learn, lightgbm, matplotlib, seaborn (semuanya tersedia di Colab).

## Dataset

UNSW-NB15 dibuat oleh Cyber Range Lab, UNSW Canberra. Dataset bebas digunakan untuk riset akademik dan tidak boleh digunakan untuk tujuan komersial. Unduh dari halaman resmi: https://research.unsw.edu.au/projects/unsw-nb15-dataset

Jika menggunakan dataset ini, sitasi paper berikut:

- N. Moustafa and J. Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)," *Military Communications and Information Systems Conference (MilCIS)*, IEEE, 2015.
- N. Moustafa and J. Slay, "The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set," *Information Security Journal: A Global Perspective*, 2016.

## Penggunaan AI

Sesuai ketentuan tugas, kami menyatakan penggunaan AI assistant (Claude) untuk: _[sesuaikan, misalnya: membantu memeriksa hasil cleaning data, menyusun kode pipeline preprocessing, dan menjelaskan konsep data leakage]_. Seluruh kode telah diperiksa, dijalankan, dan dipahami oleh anggota kelompok.
