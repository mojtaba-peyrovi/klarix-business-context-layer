"""Download the two Olist datasets from Kaggle into data/raw/.

Credentials are read by the kaggle package from ~/.kaggle/kaggle.json.
"""
from pathlib import Path

DATASETS = {
    "brazilian-ecommerce": "olistbr/brazilian-ecommerce",
    "marketing-funnel": "olistbr/marketing-funnel-olist",
}
RAW = Path(__file__).parent / "raw"


def main() -> None:
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    for folder, slug in DATASETS.items():
        target = RAW / folder
        target.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {slug} -> {target}")
        api.dataset_download_files(slug, path=str(target), unzip=True, quiet=False)
    for csv in sorted(RAW.rglob("*.csv")):
        print(csv.relative_to(RAW))


if __name__ == "__main__":
    main()
