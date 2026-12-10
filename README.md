# OrgSpace — Platform Manajemen Organisasi

**Live Demo:** [https://orgspace-nine.vercel.app](https://orgspace-nine.vercel.app)

**OrgSpace** adalah aplikasi berbasis web untuk membantu organisasi mahasiswa/komunitas mengelola anggota, divisi, program kerja, serta pembagian tugas dalam satu platform terpusat.

## Latar Belakang & Solusi
Banyak organisasi kampus masih mengelola struktur kepengurusan, pembagian tugas (PIC), dan progres program kerja secara terpisah melalui *spreadsheet* dan grup chat, sehingga sering terjadi miskomunikasi dan keterlambatan *deadline*. OrgSpace menyatukan manajemen anggota per divisi, penugasan program kerja, serta pemantauan status penyelesaian secara real-time dalam satu alur kerja yang terstruktur.

---

## Fitur Utama

### 1. Autentikasi & Manajemen Workspace
- Registrasi, login, dan pengelolaan sesi pengguna.
- Membuat dan mengelola workspace organisasi secara terpusat.

### 2. Manajemen Organisasi & Anggota
- Mengelola data anggota organisasi dan perannya.
- Mengelompokkan anggota berdasarkan divisi.
- Mengelola periode kepengurusan dan tampilan struktur organisasi.

### 3. Manajemen Program Kerja
- Membuat, melihat, memperbarui, dan menghapus (CRUD) program kerja.
- Mengelompokkan program kerja berdasarkan divisi terkait.
- Menentukan Person in Charge (PIC), tenggat waktu (*deadline*), dan status progres.

### 4. Manajemen Tugas & Pemantauan Progres
- Memecah program kerja menjadi daftar tugas spesifik untuk tiap anggota.
- Memantau status pengerjaan tugas dan perkembangan keseluruhan program kerja.

---

## Teknologi yang Digunakan & Arsitektur Teknis

Project ini menerapkan beberapa teknologi dan konsep di luar materi dasar kelas:

1. **Django (Python Web Framework — Arsitektur MVT):**
   - **Alasan Pemilihan:** Menyediakan struktur proyek yang modular (*apps* terpisah untuk `accounts`, `organizations`, `programs`), sistem ORM untuk relasi antar-tabel (Organisasi → Divisi → Program Kerja → Tugas), serta sistem autentikasi bawaan yang aman.
   - **Cara Kerja:** Permintaan pengguna diarahkan melalui `urls.py` ke `views.py` untuk memproses logika bisnis, mengambil/menyimpan data lewat `models.py` (Django ORM), lalu merender tampilan dinamis ke template HTML.
2. **PostgreSQL (Neon Serverless) & `dj-database-url`:**
   - **Alasan Pemilihan:** Menggunakan database relasional berbasis cloud (PostgreSQL) agar data persisten saat di-deploy secara *serverless* dan mendukung relasi data yang kompleks antaranggota, divisi, dan tugas.
   - **Cara Kerja:** Koneksi database dikonfigurasi melalui *environment variable* `DATABASE_URL` yang diparsing oleh `dj-database-url` pada `config/settings.py`.
3. **WhiteNoise & Vercel Serverless Deployment:**
   - **Alasan Pemilihan:** Memungkinkan aplikasi Django di-deploy secara *online* sehingga dapat diakses langsung tanpa konfigurasi server manual.
   - **Cara Kerja:** `vercel.json` mengarahkan seluruh request HTTP ke entry point `config/wsgi.py`, sementara WhiteNoise menangani penyajian file statis (CSS/JS/aset) langsung dari aplikasi Django.

**Ringkasan Tech Stack:**
- **Backend:** Python 3.13, Django 6.1.3
- **Frontend:** HTML5, CSS3, JavaScript
- **Database:** PostgreSQL (Neon) / SQLite (pengembangan lokal)
- **Deployment & Static Files:** Vercel, WhiteNoise, `dj-database-url`, `psycopg2-binary`

---

## Struktur Project

```text
OrgSpace/
├── accounts/           # Autentikasi dan manajemen pengguna
├── config/             # Konfigurasi utama Django (settings.py, urls.py, wsgi.py)
├── organizations/      # Modul workspace, divisi, periode, dan struktur anggota
├── programs/           # Modul program kerja, PIC, tugas, dan progres
├── static/             # Aset statis (CSS, JS, gambar)
├── templates/          # Template HTML antarmuka pengguna
├── manage.py           # Entry point CLI Django
├── requirements.txt    # Daftar dependensi Python
├── vercel.json         # Konfigurasi routing & runtime deployment Vercel
└── README.md