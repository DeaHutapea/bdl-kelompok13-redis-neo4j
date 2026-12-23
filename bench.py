"""Benchmark Redis vs Neo4j pada ogbn-arxiv.  Pakai: python bench.py redis   |   python bench.py neo4j"""
import csv, gzip, json, sys, time, urllib.request, zipfile
from pathlib import Path
import numpy as np

URL = "http://snap.stanford.edu/ogb/data/nodeproppred/arxiv.zip"
RUNS, BATCH, N_READ, N_UPDATE, N_AGG, N_VEC, K = 3, 1000, 10000, 10000, 100, 200, 10

def load_data():
    z = Path("arxiv.zip")
    if not z.exists():
        urllib.request.urlretrieve(URL, z)
    if not Path("arxiv").exists():
        zipfile.ZipFile(z).extractall(".")
    def read(name, dtype):
        with gzip.open(f"arxiv/raw/{name}.csv.gz", "rt") as f:
            return np.loadtxt(f, delimiter=",", dtype=dtype, ndmin=2)
    return (read("node-feat", np.float32), read("node-label", np.int64)[:, 0],
            read("node_year", np.int64)[:, 0], read("edge", np.int64))

def batches(n):
    for i in range(0, n, BATCH):
        yield range(i, min(i + BATCH, n))

def timed(fn, items):
    lat = []
    start = time.perf_counter()
    for x in items:
        t = time.perf_counter()
        fn(x)
        lat.append((time.perf_counter() - t) * 1000)
    total = time.perf_counter() - start
    return {"ops_per_s": len(lat) / total, "avg_ms": float(np.mean(lat)),
            "p95_ms": float(np.percentile(lat, 95)), "p99_ms": float(np.percentile(lat, 99))}

class RedisDB:
    def __init__(self):
        import redis
        self.r = redis.Redis()
    def reset(self):
        self.r.flushall()
        try:
            self.r.execute_command("FT.DROPINDEX", "idx")
        except Exception:
            pass                             # indeks belum ada
        self.r.execute_command(
            "FT.CREATE", "idx", "ON", "HASH", "PREFIX", 1, "paper:", "SCHEMA",
            "label", "NUMERIC", "year", "NUMERIC",
            "vec", "VECTOR", "HNSW", 10, "TYPE", "FLOAT32", "DIM", 128,
            "DISTANCE_METRIC", "COSINE", "M", 16, "EF_CONSTRUCTION", 200)
    def load(self, feat, label, year, edge):
        for b in batches(len(feat)):
            p = self.r.pipeline(transaction=False)
            for i in b:
                p.hset(f"paper:{i}", mapping={"label": int(label[i]), "year": int(year[i]),
                                              "vec": feat[i].tobytes()})
            p.execute()
        for b in batches(len(edge)):
            p = self.r.pipeline(transaction=False)
            for i in b:
                p.sadd(f"cites:{edge[i, 0]}", int(edge[i, 1]))
            p.execute()
    def wait_index(self):
        while True:
            info = self.r.execute_command("FT.INFO", "idx")
            d = dict(zip(info[::2], info[1::2]))
            if float(d[b"percent_indexed"]) >= 1:
                return
            time.sleep(1)
    def read(self, i):
        self.r.hgetall(f"paper:{i}")
    def agg(self, year):
        self.r.execute_command("FT.AGGREGATE", "idx", f"@year:[{year} {year}]",
                               "GROUPBY", 1, "@label", "REDUCE", "COUNT", 0, "AS", "n",
                               "LIMIT", 0, 100)
    def update(self, i):
        self.r.hset(f"paper:{i}", "year", 2021)
    def hop2(self, i):
        first = self.r.smembers(f"cites:{i}")
        p = self.r.pipeline(transaction=False)
        for n in first:
            p.smembers(f"cites:{int(n)}")
        set().union(*p.execute())
    def search(self, v):
        res = self.r.execute_command(
            "FT.SEARCH", "idx", f"*=>[KNN {K} @vec $v EF_RUNTIME 100 AS dist]",
            "PARAMS", 2, "v", v.tobytes(), "SORTBY", "dist",
            "RETURN", 1, "dist", "LIMIT", 0, K, "DIALECT", 2)
        return [int(key.split(b":")[1]) for key in res[1::2]]

class Neo4jDB:
    def __init__(self):
        from neo4j import GraphDatabase
        self.d = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password123"))
    def q(self, query, **params):
        with self.d.session() as s:
            return list(s.run(query, **params))
    def reset(self):
        self.q("DROP INDEX paper_vec IF EXISTS")
        self.q("MATCH (n) CALL { WITH n DETACH DELETE n } IN TRANSACTIONS OF 5000 ROWS")
        self.q("CREATE CONSTRAINT paper_id IF NOT EXISTS FOR (p:Paper) REQUIRE p.id IS UNIQUE")
        self.q("CREATE INDEX paper_year IF NOT EXISTS FOR (p:Paper) ON (p.year)")
        self.q("""CREATE VECTOR INDEX paper_vec FOR (p:Paper) ON p.vec OPTIONS {indexConfig: {
                  `vector.dimensions`: 128, `vector.similarity_function`: 'cosine',
                  `vector.hnsw.m`: 16, `vector.hnsw.ef_construction`: 200,
                  `vector.quantization.enabled`: false}}""")
    def load(self, feat, label, year, edge):
        for b in batches(len(feat)):
            self.q("""UNWIND $rows AS r CREATE (:Paper {id: r.id, label: r.label,
                      year: r.year, vec: r.vec})""",
                   rows=[{"id": i, "label": int(label[i]), "year": int(year[i]),
                          "vec": feat[i].tolist()} for i in b])
        for b in batches(len(edge)):
            self.q("""UNWIND $rows AS r MATCH (a:Paper {id: r[0]}), (c:Paper {id: r[1]})
                      CREATE (a)-[:CITES]->(c)""", rows=[edge[i].tolist() for i in b])
    def wait_index(self):
        self.q("CALL db.awaitIndexes(3600)")
    def read(self, i):
        self.q("MATCH (p:Paper {id: $i}) RETURN properties(p)", i=i)
    def agg(self, year):
        self.q("MATCH (p:Paper) WHERE p.year = $y RETURN p.label, count(*)", y=year)
    def update(self, i):
        self.q("MATCH (p:Paper {id: $i}) SET p.year = 2021", i=i)
    def hop2(self, i):
        self.q("MATCH (:Paper {id: $i})-[:CITES]->()-[:CITES]->(x) RETURN DISTINCT x.id", i=i)
    def search(self, v):
        res = self.q("""CALL db.index.vector.queryNodes('paper_vec', $k, $v)
                        YIELD node RETURN node.id AS id""", k=K, v=v.tolist())
        return [r["id"] for r in res]

def main(name):
    db = {"redis": RedisDB, "neo4j": Neo4jDB}[name]()
    feat, label, year, edge = load_data()
    rng = np.random.default_rng(42)          # beban kerja identik untuk kedua database
    n = len(feat)
    ids = [int(i) for i in rng.integers(0, n, N_READ)]
    upd = [int(i) for i in rng.integers(0, n, N_UPDATE)]
    years = [int(y) for y in rng.choice(year, N_AGG)]
    qids = rng.choice(n, N_VEC, replace=False)
    norm = feat / np.linalg.norm(feat, axis=1, keepdims=True)
    truth = [set(np.argpartition(-(norm @ norm[i]), K)[:K].tolist()) for i in qids]  # brute force
    rows = []
    for run in range(1, RUNS + 1):
        print(f"[{name}] run {run}: bulk load ...")
        db.reset()
        t = time.perf_counter()
        db.load(feat, label, year, edge)
        db.wait_index()                      # waktu load mencakup pembangunan indeks
        secs = time.perf_counter() - t
        rows.append((run, "bulk_load", "seconds", secs))
        rows.append((run, "bulk_load", "nodes_plus_edges_per_s", (n + len(edge)) / secs))
        for i in ids[:1000]:                 # warm-up
            db.read(i)
        found = []
        tests = {"read_by_key": (db.read, ids), "filter_agg": (db.agg, years),
                 "traversal_2hop": (db.hop2, ids[:1000]),
                 "vector_topk": (lambda i: found.append(db.search(feat[i])), qids),
                 "update": (db.update, upd)}  # update paling akhir agar data baca tidak berubah
        for test, (fn, items) in tests.items():
            print(f"[{name}] run {run}: {test}")
            rows += [(run, test, m, v) for m, v in timed(fn, items).items()]
        recall = np.mean([len(t & set(f)) / K for t, f in zip(truth, found)])
        rows.append((run, "vector_topk", "recall_at_10", float(recall)))
    Path("results").mkdir(exist_ok=True)
    with open(f"results/{name}_raw.csv", "w", newline="") as f:
        csv.writer(f).writerows([("run", "test", "metric", "value"), *rows])
    with open(f"results/{name}_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("test", "metric", "mean", "std"))
        for key in dict.fromkeys((r[1], r[2]) for r in rows):
            vals = [r[3] for r in rows if (r[1], r[2]) == key]
            w.writerow((*key, np.mean(vals), np.std(vals, ddof=1)))
    print("Selesai: folder results/")

if __name__ == "__main__":
    main(sys.argv[1])
