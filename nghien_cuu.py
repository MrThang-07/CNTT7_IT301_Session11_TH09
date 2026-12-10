"""Đo bộ nhớ đỉnh của workload trên SlowEditor và FastEditor. Chạy: python nghien_cuu.py"""
import tracemalloc

from soan_van_ban import SlowEditor, FastEditor, workload

SIZES = (1000, 2000)


def peak_memory(cls, n):
    """Bộ nhớ đỉnh (MB) khi chạy workload(cls, n)."""
    tracemalloc.start()
    workload(cls, n)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / (1024 * 1024)


def main():
    """In bảng bộ nhớ đỉnh và số lần tăng khi n tăng gấp đôi."""
    results = {}
    print("n | bản cũ (MB) | bản mới (MB)")
    for n in SIZES:
        results[n] = (peak_memory(SlowEditor, n), peak_memory(FastEditor, n))
        print(f"{n} | {results[n][0]:.2f} | {results[n][1]:.2f}")
    small, large = results[SIZES[0]], results[SIZES[1]]
    print(f"n tăng gấp đôi: bản cũ tăng {large[0] / small[0]:.1f} lần, bản mới tăng {large[1] / small[1]:.1f} lần")


if __name__ == "__main__":
    main()
