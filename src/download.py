#This script downloads the necessary CSV files for the project and verifies their integrity.

import urllib.request
import urllib.error
import os

# Check if the file actually exists on the disk


def verify_download(filename):
    if os.path.exists(filename):
        # Confirming data was downlaoded.
        if os.path.getsize(filename) > 0:
            print(f"Verification Success: {filename} is present and contains data.")
            return True
        else:
            print(f"Verification Failed: {filename} exists but is empty (0 bytes).")
            return False
    else:
        print(f"Verification Failed: {filename} was not found.")
        return False


# Confirm data was downloaded and readable
def verify_csv_content(filename):
    try:
        with open(filename, "r") as f:
            first_line = f.readline()
            # Check if the first line has a comma
            if "," in first_line:
                print(
                    f"Content Verification Success: {filename} appears to be valid CSV."
                )
                return True
            else:
                print(
                    f"Content Verification Failed: {filename} does not look like a valid CSV."
                )
                return False
    except Exception as e:
        print(f"Error reading file for verification: {e}")
        return False


# Confirming data is reachable
def safe_download(url, filename):
    try:
        print(f"Attempting to download {filename}...")
        urllib.request.urlretrieve(url, filename)
        print(f"Successfully downloaded {filename}!")
        return True
    except urllib.error.URLError as e:
        print(f"Network error downloading {filename}: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error downloading {filename}: {e}")
        return False


if __name__ == "__main__":
    tasks = {
        "https://raw.githubusercontent.com/cwhkami007/Lahmann-Baseball-Database-2025-2026-Salary-Updated-2024-/refs/heads/main/moneyballdatabase/Batting.csv": "batting.csv",
        "https://raw.githubusercontent.com/cwhkami007/Lahmann-Baseball-Database-2025-2026-Salary-Updated-2024-/main/moneyballdatabase/Salaries.csv": "salary.csv",
        "https://raw.githubusercontent.com/SeanG347/LahmanBaseballDatabase/refs/heads/main/People.csv": "people.csv",
    }
    data_dir = "data/raw"
    os.makedirs(data_dir, exist_ok=True)

    all_downloads_successful = True
    for url, filename in tasks.items():
        filepath = os.path.join(data_dir, filename)
        success = safe_download(url, filepath)

        if success:
            if not verify_download(filepath) or not verify_csv_content(filepath):
                all_downloads_successful = False
        else:
            all_downloads_successful = False

    for url, filename in tasks.items():
        filepath = os.path.join(data_dir, filename)
        success = safe_download(url, filepath)

        if success:
            if not verify_csv_content(filepath):
                all_downloads_successful = False
        else:
            all_downloads_successful = False

    # Final report
    print("\n" + "=" * 30)
    if all_downloads_successful:
        print("SUCCESS: All data downloaded and verified!")
        print("Data is ready for analysis.")
    else:
        print("FAILURE: One or more files failed to download or verify correctly.")
        print("Please check your internet connection or the source URLs.")
        input("\nPress Enter to continue...")
    print("=" * 30)
