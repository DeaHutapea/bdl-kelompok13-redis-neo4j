# Catatan Analisis Redis

Diisi oleh: Paula Tambunan

_Lembar dan tabel disiapkan dengan bantuan Claude; isian di bawahnya ditulis sendiri._

## Data hasil benchmark (rata-rata 3 run)

| Metrik | Redis | Neo4j |
|---|---|---|
| Bulk load (s) | 94,85 | 108,22 |
| Read by key (ops/s) | 2.765,73 | 619,72 |
| Filter/agregasi (ops/s) | 52,40 | 104,66 |
| Update (ops/s) | 766,16 | 176,22 |
| Traversal 2-hop (ops/s) | 1.202,91 | 295,23 |
| Vektor top-10 (ops/s) | 1.125,63 | 57,74 |
| Recall@10 | 0,979 | 0,800 |

## Catatan saya

### Bagian paper dan referensi yang saya cek


### Hasil yang menonjol dan dugaan penyebabnya


### Kelemahan Redis untuk chatbot akademik


### Yang perlu diperbaiki di paper


