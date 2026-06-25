"""Replay a synthetic feed through the normaliser and print stats + sample queries."""
from __future__ import annotations

import argparse

from unitybridge.ingest import stream
from unitybridge.normalizer import normalize_batch
from unitybridge.store.order_store import OrderStore


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=500)
    args = parser.parse_args()

    result = normalize_batch(stream(args.n))
    store = OrderStore()
    store.add(result.orders)

    print(f"\ningested {result.total} messages "
          f"(FIX / JSON / CSV) -> {len(result.orders)} normalised, "
          f"{len(result.errors)} errors  [{result.success_rate:.2%} ok]")
    print("\np50 latency by venue (ms):")
    for venue, p50 in store.latency_p50_by_venue().items():
        print(f"  {venue:<10} {p50}")
    print(f"\nreject rate on TRQX: {store.reject_rate('TRQX')}%")
    print(f"status mix: {store.status_counts()}\n")


if __name__ == "__main__":
    main()
