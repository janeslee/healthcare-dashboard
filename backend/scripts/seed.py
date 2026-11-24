"""Seed the database with synthetic data.

Synthetic data only: never load real PHI. Seeding lives here, not in migrations.
Run with: uv run python -m scripts.seed
"""


def main() -> None:
    raise NotImplementedError("No models yet; add synthetic seed data here.")


if __name__ == "__main__":
    main()
