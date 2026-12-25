import time
from simulator.generators import generate_payload_pair
from app.validation.engine import validate_payload


def run_benchmark(sizes=(1000, 10000, 100000)):
    for size in sizes:
        pair = generate_payload_pair(1001, "S7", size)
        started = time.perf_counter()
        validate_payload(pair["expected"], pair["actual"], {
            "matching_keys": ["order_id"],
            "required_checks": ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES"],
        })
        elapsed = time.perf_counter() - started
        print({"rows": size, "elapsed_seconds": round(elapsed, 4), "rows_per_second": round(size / elapsed, 1)})


if __name__ == "__main__":
    run_benchmark()
