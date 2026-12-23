# Catatan Analisis Neo4j

Diisi oleh: Grasia Simanullang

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

### Bagian paper yang saya cek
(centang setelah benar-benar dibaca)

- [ ] 2.2 Basis Data Graf dan Neo4j, serta 2.3 Knowledge Graph dan GraphRAG
- [ ] 3.3 Model data (node :Paper, relasi :CITES, indeks vektor)
- [ ] 3.6 Ancaman terhadap validitas
- [ ] 4.2 Hasil benchmark (Tabel 4 dan Gambar 3)
- [ ] 5.4 Studi kasus chatbot akademik

### Referensi yang saya buka
(centang setelah benar-benar dibuka)

- [ ] Neo4j, Vector indexes: https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/
- [ ] Neo4j, The impact of indexes on query performance: https://neo4j.com/docs/cypher-manual/current/indexes/search-performance-indexes/using-indexes/
- [ ] Neo4j, Memory configuration: https://neo4j.com/docs/operations-manual/current/performance/memory-configuration/
- [ ] Neo4j, Vector index memory configuration: https://neo4j.com/docs/operations-manual/current/performance/vector-index-memory-configuration/

### Menurut saya Neo4j unggul di filter/agregasi karena ...

Neo4j mencapai 104,66 ops/s, sekitar dua kali Redis (52,40 ops/s), dengan p95 16,20 ms dibanding 35,21 ms. Dugaan saya, penyebabnya adalah indeks pada properti year yang membantu menyaring node, lalu penghitungan per label selesai di server dalam satu kueri Cypher. Dugaan ini belum dibuktikan karena rencana eksekusi kueri (PROFILE) tidak diperiksa.

Di luar hasil angka, Neo4j juga cocok untuk relasi seperti mata kuliah, prasyarat, dan dosen, karena relasi disimpan langsung dan mudah ditelusuri dengan Cypher. Ini keunggulan pemodelan, bukan kecepatan: pada traversal 2-hop kami, Redis tetap lebih cepat.

### Kelemahan Neo4j dibanding Redis pada hasil kami

1. Read by key: 619,72 vs 2.765,73 ops/s. Variasinya juga besar (± 141,74), jadi perlu dibaca hati-hati.
2. Update: 176,22 vs 766,16 ops/s.
3. Traversal 2-hop: 295,23 vs 1.202,91 ops/s, walaupun Neo4j adalah basis data graf.
4. Vektor top-10: 57,74 vs 1.125,63 ops/s, dengan recall@10 lebih rendah (0,800 vs 0,979). Parameter pencarian kedua sistem belum disetarakan.
5. Bulk load: 108,22 vs 94,85 detik.
6. Sumber daya: memori 2.147,3 vs 356,8 MiB dan penyimpanan 3.787 vs 208 MiB (diukur satu kali).

### Yang perlu diperbaiki di paper

1. Menyetarakan recall dulu (mencoba menambah jumlah kandidat di Neo4j) sebelum membandingkan kecepatan vektor.
2. Memeriksa rencana kueri agregasi dengan PROFILE agar penjelasan keunggulan Neo4j tidak sekadar dugaan.
3. Menguji traversal yang lebih dalam (3 hop atau lebih) sebelum menyimpulkan soal kemampuan graf.
4. Membuat ulang volume di antara run sebelum mengukur penyimpanan.
5. Menjelaskan bahwa hasil berlaku untuk satu klien, satu dataset, dan konfigurasi memori ini.
