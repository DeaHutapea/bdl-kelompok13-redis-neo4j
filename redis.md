# Catatan Analisis Redis

Diisi oleh: Paula Tambunan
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
Menurut saya, Redis unggul pada operasi read by key, update,
dan vector search karena hasil pengujiannya menunjukkan
throughput yang lebih tinggi dibandingkan Neo4j.

Keunggulan tersebut relevan untuk chatbot akademik yang
membutuhkan pengambilan informasi secara cepat dan pencarian
dokumen berdasarkan kemiripan semantik.

Namun, Redis bukan berarti selalu menjadi pilihan terbaik.
Untuk pengelolaan relasi pengetahuan yang kompleks dan
operasi agregasi, Neo4j masih memiliki keunggulan dalam
pengujian yang dilakukan.

### Bagian paper dan referensi yang saya cek
Bagian paper yang saya cek:
- Bagian pembahasan Redis sebagai database untuk penyimpanan dan pengambilan data.
- Bagian pengujian performa Redis, khususnya read by key, update, traversal, dan vector search.
- Bagian perbandingan Redis dengan Neo4j.
- Bagian evaluasi penggunaan Redis untuk chatbot akademik.

Referensi yang saya buka:
1. Redis Documentation – Data Types
   https://redis.io/docs/latest/develop/data-types/

2. Redis Documentation – Vector Search
   https://redis.io/docs/latest/stack/search/reference/vectors/

3. Redis Documentation – Querying Data
   https://redis.io/docs/latest/interact/search-and-query/query/

Ketiga referensi tersebut digunakan untuk memahami struktur data Redis,
kemampuan pencarian berbasis vektor, serta kemampuan filtering dan agregasi.


### Hasil yang menonjol dan dugaan penyebabnya

Menurut saya, Redis menunjukkan keunggulan pada sebagian besar
pengujian, terutama read by key, update, traversal 2-hop, dan
vector top-10.

Hasil read by key Redis mencapai 2.765,73 ops/s, jauh lebih tinggi
dibandingkan Neo4j yang memperoleh 619,72 ops/s. Hal ini diduga
berkaitan dengan karakteristik Redis sebagai penyimpanan berbasis
struktur data yang mendukung akses data secara langsung melalui key.

Pada pengujian update, Redis juga memperoleh 766,16 ops/s,
sedangkan Neo4j hanya 176,22 ops/s.

Keunggulan paling menonjol terlihat pada vector top-10.
Redis memperoleh 1.125,63 ops/s dengan Recall@10 sebesar 0,979.
Artinya, pada konfigurasi pengujian ini Redis mampu melakukan
pencarian vektor dengan throughput lebih tinggi dan hasil retrieval
yang lebih mendekati kumpulan hasil relevan pembanding.

Namun, Redis tidak unggul pada semua aspek. Neo4j memperoleh
hasil lebih tinggi pada filter/agregasi, yaitu 104,66 ops/s,
dibandingkan Redis sebesar 52,40 ops/s.

Menurut saya, perbedaan ini menunjukkan bahwa performa database
bergantung pada jenis operasi dan karakteristik data yang diproses.
Redis lebih menonjol pada akses dan pembaruan data serta pencarian
vektor dalam pengujian ini, sedangkan Neo4j lebih baik pada
pengujian filter/agregasi.


### Kelemahan Redis untuk chatbot akademik

Menurut saya, Redis memiliki beberapa keterbatasan apabila
digunakan sebagai database utama untuk chatbot akademik.

1. Pengelolaan relasi data kompleks.
   Redis tidak secara khusus dirancang sebagai graph database.
   Hubungan kompleks antara mata kuliah, materi, referensi,
   dosen, dan topik pembelajaran membutuhkan pemodelan tambahan.

2. Filtering dan agregasi.
   Berdasarkan benchmark, Redis memperoleh 52,40 ops/s,
   lebih rendah dibandingkan Neo4j sebesar 104,66 ops/s.
   Hal ini perlu diperhatikan jika chatbot membutuhkan
   pengolahan dan pengelompokan informasi akademik.

3. Ketergantungan pada kualitas embedding.
   Vector search membantu menemukan dokumen yang relevan
   berdasarkan kemiripan semantik, tetapi tidak menjamin
   jawaban chatbot selalu benar atau sesuai konteks akademik.

4. Kebutuhan pengelolaan sumber informasi.
   Chatbot akademik perlu mempertahankan keterkaitan antara
   jawaban, dokumen sumber, halaman, dan referensi.
   Kemampuan pencarian Redis saja belum cukup untuk menjamin
   jawaban memiliki sitasi yang benar.

Dengan demikian, Redis berpotensi digunakan untuk mendukung
retrieval dan caching, tetapi penerapannya tetap membutuhkan
mekanisme tambahan untuk pengelolaan relasi pengetahuan,
validasi informasi, dan penyertaan sumber jawaban.


### Yang perlu diperbaiki di paper

Menurut saya, beberapa hal yang perlu diperbaiki adalah:

1. Memperjelas alasan pemilihan Redis untuk chatbot akademik,
   khususnya hubungannya dengan kebutuhan pencarian informasi
   berbasis semantik.

2. Menjelaskan konfigurasi benchmark yang digunakan agar
   perbandingan Redis dan Neo4j dapat dipahami secara adil.

3. Menambahkan penjelasan mengenai hasil filter/agregasi,
   karena Redis memperoleh performa lebih rendah dibandingkan Neo4j.

4. Memperjelas makna Recall@10 dan hubungannya dengan kualitas
   retrieval dokumen akademik.

5. Menjelaskan bahwa kecepatan retrieval tidak secara langsung
   menunjukkan kebenaran jawaban yang dihasilkan chatbot.

6. Memperkuat pembahasan mengenai keterbatasan Redis dalam
   mengelola relasi pengetahuan akademik yang kompleks.

