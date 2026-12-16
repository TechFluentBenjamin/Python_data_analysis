#Main driver program
# Used to call all other scripts in the src folder

import os
import subprocess
import sys



def handle_download(): 
    if not os.path.exists("src/download.py"):
        print("\n“download.py was not found.”")
    else:
        subprocess.run([sys.executable, "src/download.py"])
        print("\n“Download successful.”")


def handle_analyze(): 
    if not os.path.exists("src/analyze.py"):
        print("\n“Analyze.py was not found.”")
    else:
        subprocess.run([sys.executable, "src/analyze.py"])
        print("\n“Analysis succcessful.”")


def handle_clean(): 
    if not os.path.exists("src/clean.py"):
        print("\nError: clean.py was not found.")
    else:
        subprocess.run([sys.executable, "src/clean.py"])
        print("\n“Successfully cleaned the files.”")


def handle_summary(): 
    if not os.path.exists("src/summarystats.py"):
        print("\nError: summarystats.py was not found.")
    else:
        subprocess.run([sys.executable, "src/summarystats.py"])
        print("\n“Successfully displayed the summary statistics.”")


def handle_group(): 
    if not os.path.exists("src/grouping.py"):
        print("\n“Grouping.py was not found.“")
    else:
        subprocess.run([sys.executable, "/src/grouping.py"])
        print("\n“Grouping complete.”")


def handle_chart(): 
    if not os.path.exists("src/chart.py"):
        print("\nError: chart.py was not found.")
    else:
        subprocess.run([sys.executable, "src/chart.py"])
        print("\n“Successfully created the charts.”")

if __name__ == "__main__":
    handle_download()
    handle_analyze()
    handle_clean()
    handle_summary()
    handle_group()
    handle_chart()
