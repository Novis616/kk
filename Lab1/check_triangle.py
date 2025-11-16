import sys
import subprocess

def run_triangle(a, b, c):
    try:
        completed = subprocess.run(
            [sys.executable, "triangle.py", a, b, c],
            capture_output=True,
            text=True
        )
        if completed.returncode != 0:
            return None
        return completed.stdout.strip()
    except Exception:
        return None

def process_file(input_path, output_path):
    try:
        with open(input_path, "r", encoding="utf-8") as f_in, open(output_path, "w", encoding="utf-8") as f_out:
            for line in f_in:
                stripped = line.strip()
                if not stripped:
                    continue
                hash_pos = stripped.find("#")
                if hash_pos != -1:
                    stripped = stripped[:hash_pos].strip()
                if not stripped:
                    continue
                parts = stripped.split()
                if len(parts) < 4:
                    f_out.write("error;\n")
                    continue
                a, b, c = parts[0], parts[1], parts[2]
                expected = " ".join(parts[3:])
                actual = run_triangle(a, b, c)
                if actual is None:
                    f_out.write("error;\n")
                elif actual == expected:
                    f_out.write("success;\n")
                else:
                    f_out.write("error;\n")
    except Exception:
        with open(output_path, "w", encoding="utf-8") as f_out:
            f_out.write("error;\n")

def main():
    if len(sys.argv) != 3:
        print("Usage: python check_triangle.py input.txt output.txt")
        return
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    process_file(input_path, output_path)

if __name__ == "__main__":
    main()