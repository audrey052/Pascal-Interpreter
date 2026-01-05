import sys
import re

variables = {}

def run_pascal_code(source):
    lines = source.splitlines()

    for line in lines:
        line = line.strip()

        if line.startswith("WRITELN('"):
            text = re.findall(r"'(.*?)'", line)
            if text:
                print(text[0])

        if line.startswith("FOR"):
            start = int(re.findall(r":=\s*(\d+)", line)[0])
            end = int(re.findall(r"TO\s*(\d+)", line)[0])

            for num in range(start, end + 1):
                if num % 2 != 0:
                    print(num, end="  ")

def main():
    if len(sys.argv) != 2:
        print("Usage: python Pascal.py <file.pas>")
        sys.exit(1)

    run_pascal_code(sys.argv[1])

if __name__ == "__main__":
    main()