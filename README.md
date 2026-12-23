# Benchmark Redis vs Neo4j (OGBN-Arxiv)

Kelompok 13, Basis Data Lanjut (12S3102), Institut Teknologi Del
Anggota: Dea Hutapea, Paula Tambunan, Grasia Simanullang

Perbandingan Redis 8.0 dan Neo4j 5.26 Community pada dataset OGBN-Arxiv (169.343 node, 1.166.243 sisi, embedding 128 dimensi).

## Isi repositori

| File | Kegunaan |
|---|---|
| `bench.py` | Skrip benchmark (3 run per database) |
| `docker-compose.yml` | Konfigurasi container, batas 4 CPU dan 4 GB |
| `requirements.txt` | Pustaka Python yang dipakai |
| `versi_pustaka.txt` | Hasil `pip freeze` saat pengujian |
| `results/` | Hasil mentah (`*_raw.csv`) dan ringkasan (`*_summary.csv`) |

## Lingkungan pengujian

- Intel Core i5-12450HX, RAM sekitar 12 GB, SSD
- Windows 11 Home, Docker Desktop 4.103.0 (Engine 29.10.2), Python 3.13.14

## Cara menjalankan (Windows PowerShell)

Buka PowerShell di folder repositori, dengan Docker Desktop sudah berjalan.

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Jalankan **satu database pada satu waktu**.

> `bench.py` menghapus seluruh data Redis/Neo4j di `localhost`, dan `docker compose down -v` menghapus volume pengujian.

Redis:

```powershell
docker compose up -d redis
docker compose exec redis redis-cli ping      # tunggu PONG
python bench.py redis
docker stats --no-stream
docker compose exec redis du -sm /data
docker compose down -v
```

Neo4j:

```powershell
docker compose up -d neo4j
docker compose logs neo4j                     # tunggu "Started"
python bench.py neo4j
docker stats --no-stream
docker compose exec neo4j du -sm /data
docker compose down -v
```

Dataset diunduh otomatis saat pertama kali dijalankan. Peringatan `deprecated` dari Neo4j tidak menghentikan pengujian.

## Ringkasan hasil (rata-rata 3 run)

| Metrik | Redis | Neo4j |
|---|---|---|
| Bulk load (s) | 94,85 | 108,22 |
| Read by key (ops/s) | 2.765,73 | 619,72 |
| Filter/agregasi (ops/s) | 52,40 | 104,66 |
| Update (ops/s) | 766,16 | 176,22 |
| Traversal 2-hop (ops/s) | 1.202,91 | 295,23 |
| Vektor top-10 (ops/s) | 1.125,63 | 57,74 |
| Recall@10 | 0,979 | 0,800 |
| Memori (MiB, sekali ukur) | 356,8 | 2.147,3 |
| Penyimpanan `/data` (MiB, sekali ukur) | 208 | 3.787 |

## Keterbatasan

- Vektor kueri tidak dikeluarkan dari hasil pencarian, sehingga memengaruhi recall@10.
- Redis menyimpan embedding sebagai FLOAT32; di Neo4j embedding dimuat dari float Python (umumnya 64-bit).
- `EF_RUNTIME` diatur di Redis, tanpa padanan di Neo4j.
- Traversal 2-hop Redis digabungkan di sisi klien.
- Satu klien tanpa konkurensi, dan volume tidak dibuat ulang antar-run.
