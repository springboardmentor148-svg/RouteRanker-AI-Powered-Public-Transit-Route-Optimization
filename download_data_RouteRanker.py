"""Download and extract Indian GTFS feeds for RouteRanker.

Save this file in the RouteRanker project root (next to README.md).

Examples (run in the RouteRanker project terminal):
    python download_data_RouteRanker.py
    python download_data_RouteRanker.py hyderabad pune
    python download_data_RouteRanker.py delhi --force
    python download_data_RouteRanker.py --url https://example.com/feed.zip --name mycity

The script stores each archive and extracts its contents into:
    data/raw/<city>/

Existing city folders and files are preserved. Cities that already contain the
four required GTFS files are skipped unless --force is supplied.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Project root is the folder containing this script.
PROJECT_ROOT = Path(__file__).resolve().parent
RAW_ROOT = PROJECT_ROOT / "data" / "raw"

REQUIRED_GTFS_FILES = {"routes.txt", "trips.txt", "stop_times.txt", "stops.txt"}
CHUNK_SIZE = 1024 * 1024

MDB = "https://files.mobilitydatabase.org/{id}/latest.zip"
FEEDS = {
    "chennai": [
        "https://raw.githubusercontent.com/ungalsoththu/ChennaiGTFS/main/data/chennai-unified-gtfs.zip"
    ],
    "ahmedabad": [
        "https://github.com/croyla/amd-gtfs/raw/main/gtfs.zip"
    ],
    "hyderabad": [MDB.format(id="mdb-3361")],
    "pune": [MDB.format(id="mdb-3137")],
    "kochi": [
        "https://jungle-bus.github.io/KochiTransport/KochiTransport.zip",
        MDB.format(id="mdb-1835"),
    ],
    "bengaluru": [
        "https://github.com/Vonter/bmtc-gtfs/raw/main/gtfs/bmtc.zip"
    ],
    "delhi": [
        "https://raw.githubusercontent.com/transitland/gtfs-archives-not-hosted-elsewhere/3db26c0092b6efeb1886a99b4fc0765122b0282b/delhi-bus.zip"
    ],
}


def find_required_gtfs_files(city_dir: Path) -> set[str]:
    """Return required GTFS basenames already present anywhere under city_dir."""
    if not city_dir.exists():
        return set()
    found = {
        path.name.lower()
        for path in city_dir.rglob("*.txt")
        if path.is_file()
    }
    return found & REQUIRED_GTFS_FILES


def validate_gtfs_zip(zip_path: Path) -> None:
    """Check that the ZIP is readable and contains the required GTFS tables."""
    if not zipfile.is_zipfile(zip_path):
        raise ValueError("The downloaded file is not a valid ZIP archive.")

    with zipfile.ZipFile(zip_path, "r") as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            raise ValueError(f"The ZIP archive failed its CRC check at: {bad_member}")

        names = {
            PurePosixPath(member.filename.replace("\\", "/")).name.lower()
            for member in archive.infolist()
            if not member.is_dir()
        }

    missing = REQUIRED_GTFS_FILES - names
    if missing:
        raise ValueError(
            "ZIP is missing required GTFS files: " + ", ".join(sorted(missing))
        )


def safe_extract(zip_path: Path, destination: Path) -> None:
    """Extract ZIP contents without allowing paths to escape the city folder."""
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()

    with zipfile.ZipFile(zip_path, "r") as archive:
        for member in archive.infolist():
            normalized_name = member.filename.replace("\\", "/")
            relative = PurePosixPath(normalized_name)

            # Reject absolute paths and parent-directory traversal.
            if relative.is_absolute() or any(part in {"..", ""} for part in relative.parts):
                raise ValueError(f"Unsafe path in ZIP archive: {member.filename}")

            # Ignore symbolic links rather than extracting them.
            mode = (member.external_attr >> 16) & 0xFFFF
            if mode and (mode & 0o170000) == 0o120000:
                continue

            output_path = destination.joinpath(*relative.parts)
            resolved_output = output_path.resolve()
            if resolved_output != root and root not in resolved_output.parents:
                raise ValueError(f"Unsafe path in ZIP archive: {member.filename}")

            if member.is_dir():
                output_path.mkdir(parents=True, exist_ok=True)
                continue

            output_path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member, "r") as source, output_path.open("wb") as target:
                shutil.copyfileobj(source, target, length=CHUNK_SIZE)


def download_to_file(url: str, destination: Path) -> None:
    """Download a URL to destination using only Python's standard library."""
    request = Request(
        url,
        headers={"User-Agent": "RouteRanker/1.0 (GTFS data downloader)"},
    )
    temporary_path = destination.with_suffix(destination.suffix + ".part")

    try:
        with urlopen(request, timeout=120) as response, temporary_path.open("wb") as output:
            while True:
                chunk = response.read(CHUNK_SIZE)
                if not chunk:
                    break
                output.write(chunk)

        validate_gtfs_zip(temporary_path)
        temporary_path.replace(destination)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise


def process_city(city: str, urls: list[str], force: bool = False) -> bool:
    """Download (if needed), validate, and extract one city's GTFS feed."""
    city_dir = RAW_ROOT / city
    city_dir.mkdir(parents=True, exist_ok=True)
    archive_path = city_dir / f"{city}_gtfs.zip"

    present = find_required_gtfs_files(city_dir)
    if REQUIRED_GTFS_FILES <= present and not force:
        print(f"[{city}] SKIPPED — all four required GTFS text files already exist.")
        return True

    # If a valid archive is already present, extract it before downloading again.
    if archive_path.exists() and not force:
        try:
            validate_gtfs_zip(archive_path)
            safe_extract(archive_path, city_dir)
            present = find_required_gtfs_files(city_dir)
            if REQUIRED_GTFS_FILES <= present:
                print(f"[{city}] Extracted existing archive: {archive_path}")
                return True
        except Exception as exc:
            print(f"[{city}] Existing ZIP could not be used: {exc}")

    for url in urls:
        try:
            print(f"[{city}] Downloading: {url}")
            download_to_file(url, archive_path)
            safe_extract(archive_path, city_dir)

            present = find_required_gtfs_files(city_dir)
            missing = REQUIRED_GTFS_FILES - present
            if missing:
                raise ValueError(
                    "Extraction finished, but these required files were not found: "
                    + ", ".join(sorted(missing))
                )

            print(f"[{city}] SUCCESS — archive saved to: {archive_path}")
            print(f"[{city}] GTFS text files extracted under: {city_dir}")
            return True
        except (HTTPError, URLError, TimeoutError, OSError, ValueError, zipfile.BadZipFile) as exc:
            print(f"[{city}] Failed with this URL: {exc}")
        except Exception as exc:
            print(f"[{city}] Unexpected error: {type(exc).__name__}: {exc}")

    print(f"[{city}] FAILED — no working feed URL was available.")
    print(
        f"Download the feed ZIP manually and place it in {city_dir}, "
        "then run this script again."
    )
    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download and extract GTFS feeds into RouteRanker's data/raw folder."
    )
    parser.add_argument(
        "cities",
        nargs="*",
        help="Cities to download (default: all configured cities).",
    )
    parser.add_argument("--url", help="Download one custom GTFS ZIP URL.")
    parser.add_argument("--name", help="City/folder name for a custom --url.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Download again even when the four required GTFS text files already exist.",
    )
    args = parser.parse_args()

    if args.url:
        city = (args.name or "custom").strip().lower()
        if not city or Path(city).name != city or city in {".", ".."}:
            parser.error("--name must be a simple folder name, such as mycity.")
        jobs = {city: [args.url]}
    else:
        if args.name:
            parser.error("Use --name only together with --url.")
        selected = args.cities or list(FEEDS.keys())
        unknown = sorted(set(selected) - set(FEEDS))
        if unknown:
            parser.error(
                f"Unknown city/cities: {', '.join(unknown)}. "
                f"Available: {', '.join(FEEDS)}"
            )
        jobs = {city: FEEDS[city] for city in selected}

    print(f"RouteRanker project folder: {PROJECT_ROOT}")
    print(f"GTFS destination folder:    {RAW_ROOT}")
    print("")

    results = {city: process_city(city, urls, force=args.force) for city, urls in jobs.items()}

    print("\nDownload summary")
    print("----------------")
    for city, success in results.items():
        print(f"{city:12} {'OK' if success else 'FAILED'}")

    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
