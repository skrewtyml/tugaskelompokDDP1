# Konvensi

## Struktur
- `organizations/` : SEMUA model + aturan akses (`access.py`). Dipegang Rere.
- `accounts/` : register, login, logout (Rere).
- Tiap orang punya app sendiri untuk view, URL, dan template:
  Nona -> `structure/`, Quintha -> `programs/`.
- Template: `templates/<nama-app>/nama.html`.
- Buat app dengan `startapp` DULU, baru daftarkan di `INSTALLED_APPS`.

## URL workspace
Semua halaman di dalam workspace memakai pola `/w/<int:workspace_id>/...`.
Pemilik app memasang URL-nya di `config/urls.py`, contoh:
`path("w/<int:workspace_id>/programs/", include("programs.urls"))`
View menerima `workspace_id` sebagai argumen.

## Aturan hak akses (WAJIB)
- Jangan tulis pengecekan role sendiri. Pakai `organizations/access.py`.
- Pola view:

    from django.contrib.auth.decorators import login_required
    from organizations.access import get_workspace_and_membership, filter_visible

    @login_required
    def program_list(request, workspace_id):
        workspace, membership = get_workspace_and_membership(request, workspace_id)
        programs = filter_visible(
            WorkProgram.objects.filter(period__workspace=workspace), membership
        )
        ...

- Queryset SELALU difilter ke workspace dulu, baru `filter_visible`.
- Untuk Task: `filter_visible(qs, membership, division_field="program__division")`.
- Cek hak akses dilakukan di server, bukan cuma menyembunyikan tombol.

## Model dan migrasi
- Hanya Rere yang menjalankan `makemigrations`. Butuh field baru? Minta ke Rere.
- Jangan edit atau hapus file di `migrations/` yang sudah di-push.
- Setelah `git pull`: `pip install -r requirements.txt` lalu `python manage.py migrate`.

## Git
- Satu branch = satu tugas kecil (`nama/tugas`). Merge lewat Pull Request, dibaca satu teman.
- Sebelum push: `git merge main`, jalankan `python manage.py test`.
- Jangan pernah commit: `venv/`, `db.sqlite3`, `.env`, `__pycache__/`.
- Pesan commit: kata kerja + apa yang berubah ("Tambah halaman daftar program").