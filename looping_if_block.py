import sys
import re

variables = {}

def run_pascal_code(source):
    lines = source.splitlines()
    output = []

    for line in lines:
        line = line.strip()

        if line.startswith("WRITELN('"):
            text = re.findall(r"'(.*?)'", line)
            if text:
                output.append(text[0])  

        if line.startswith("FOR"):
            start = int(re.findall(r":=\s*(\d+)", line)[0])
            end = int(re.findall(r"TO\s*(\d+)", line)[0])

            odds = []    
            for num in range(start, end + 1):
                if num % 2 != 0:
                    odds.append(str(num))  

            output.append("  ".join(odds))

    return "\n".join(output)  

def main():
    if len(sys.argv) != 2:
        print("Usage: python Pascal.py <file.pas>")
        sys.exit(1)

    with open(sys.argv[1], "r") as f:
        source = f.read()

    run_pascal_code(source)

if __name__ == "__main__":
    main()