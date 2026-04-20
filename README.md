# VigenCrypt — Aplikasi Web Enkripsi Vigenere Cipher

Aplikasi web untuk mengamankan data pembayaran piutang pelanggan menggunakan 
algoritma **Vigenere Cipher** (94 karakter), berbasis Python + Flask.

---

## 📋 Fitur
- ✅ Login & autentikasi user
- ✅ Enkripsi file Excel (.xlsx)
- ✅ Dekripsi file Excel terenkripsi
- ✅ Riwayat aktivitas enkripsi & dekripsi
- ✅ Unduh hasil enkripsi/dekripsi
- ✅ UI modern & minimalis (dark mode)

---

## ⚙️ Cara Install & Menjalankan

### 1. Pastikan Python sudah terinstall
```bash
python --version
# Harus Python 3.8 atau lebih baru
```

### 2. Buat virtual environment (opsional tapi disarankan)
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Jalankan aplikasi
```bash
python app.py
```

### 5. Buka browser
```
http://localhost:5000
```

---

## 🔑 Akun Default

| Username | Password  |
|----------|-----------|
| admin    | admin123  |
| user     | user123   |

---

## 📁 Struktur Folder

```
vigenere_app/
├── app.py              ← File utama Flask
├── requirements.txt    ← Daftar library
├── history.json        ← Riwayat (dibuat otomatis)
├── uploads/            ← File yang diupload (dibuat otomatis)
├── results/            ← Hasil enkripsi/dekripsi (dibuat otomatis)
└── templates/
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── enkripsi.html
    ├── dekripsi.html
    └── riwayat.html
```

---

## 🔐 Algoritma

Vigenere Cipher yang dimodifikasi dengan **94 karakter** (sesuai paper):

```
Enkripsi: Ci = (Pi + Ki) mod 94
Dekripsi: Pi = (Ci - Ki) mod 94
```

- Pi = index karakter plaintext
- Ki = index karakter kunci  
- Ci = index karakter ciphertext
- 94 = total karakter yang didukung (huruf, angka, simbol)

---

## ⚠️ Catatan Penting

- Kunci enkripsi dan dekripsi **harus sama persis**
- Simpan kunci enkripsi Anda dengan aman
- File hasil enkripsi tidak dapat dibuka tanpa kunci yang benar
- Cocok untuk dijalankan secara **lokal/LAN** (tidak untuk produksi publik tanpa HTTPS)
