"""Time the same read-only search used by the sidebar, without touching the user library."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from coach.history import database
from coach.studio_search import local_targets, search


def seed(path: Path, projects: int) -> None:
    with database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES(?,?,?)",
                         ((f"Đêm mùa hè {i:05}", f"Bản phối {j}", '{"Duration (s)": 60}')
                          for i in range(projects) for j in range(10)))
        conn.execute("CREATE TABLE grade_cases(project TEXT, take TEXT, payload TEXT, PRIMARY KEY(project,take))")
        conn.executemany("INSERT INTO grade_cases VALUES(?,?,?)",
                         ((f"Đêm mùa hè {i:05}", "Thử giọng", '{"provenance":"self-produced"}')
                          for i in range(projects)))


def benchmark(projects: int, repeats: int = 5) -> None:
    with TemporaryDirectory() as folder:
        path = Path(folder)/"studio.sqlite3"
        seed(path, projects)
        for query, count in (("dem mua he", 12), ("00001 phoi 7", 1), ("khongtimthay", 0)):
            times = []
            for _ in range(repeats + 1):
                start = perf_counter()
                hits = search(query, ["Audio Analyzer"], local_targets(path))
                times.append((perf_counter()-start)*1000)
                assert len(hits) == count
                if count == 1:
                    assert (hits[0].title, hits[0].detail) == ("Đêm mùa hè 00001", "Bản phối 7")
            print(f"{projects*11} rows | {query} | median of {repeats}: {median(times[1:]):.2f} ms")


if __name__ == "__main__":
    for size in (100, 1000):
        benchmark(size)
