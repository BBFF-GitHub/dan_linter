### Author: Jane Smith, Sam Patel
### Version: v2
### Purpose: Trims stray spaces from every cell of the CSV files in a folder, and drops rows that are left empty

# External Modules
import csv
import os
from progress.bar import Bar

# Global Variables
CSV_EXTENSION = ".csv"
EMPTY_CELL = ""


def tidyRow(row):
    return [cell.strip() for cell in row]


def isEmptyRow(row):
    return all(cell == EMPTY_CELL for cell in row)


def getRowCount(filePath):
    with open(filePath, encoding="utf-8") as file:
        return sum(1 for _ in file)


def readFile(filePath, totalRows):
    rows = []

    with open(filePath, "r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file, dialect="excel", quotechar='"')
        bar = Bar("Reading rows...", max=totalRows)
        for row in reader:
            tidied = tidyRow(row)
            if not isEmptyRow(tidied):
                rows.append(tidied)

            bar.next()

        bar.finish()

    return rows


def writeFile(filePath, rows):
    with open(filePath, "w", newline="", encoding="utf-8") as newFile:
        csv.writer(newFile).writerows(rows)


def checkFolder(folderPath):
    if not folderPath or not os.path.isdir(folderPath):
        print("Error: please enter the path of a folder that exists")
        return []

    files = [os.path.join(folderPath, item) for item in os.listdir(folderPath) if item.endswith(CSV_EXTENSION)]
    files = [path for path in files if os.path.isfile(path)]

    print(f"There are {len(files)} CSV files in the folder")
    return files


def trim(fileList):
    for filePath in fileList:
        print(f"Trimming {filePath}")
        rows = readFile(filePath, getRowCount(filePath))
        writeFile(filePath, rows)


def main():
    print("Let's trim the spaces from your CSV files...")

    try:
        folderPath = input("\nEnter the path of the folder you wish to tidy: > ").replace('"', "")
        trim(checkFolder(folderPath))
        print("\nFinished trimming files! Closing program...")
    except (OSError, csv.Error, UnicodeDecodeError) as error:
        print(f"Error: could not trim the files ({type(error).__name__}: {error})")
        input("\033[33mPress any key to exit...\033[0m")


if __name__ == "__main__":
    main()
