import sys
import math

def classify_triangle(a, b, c):
    if not math.isfinite(a) or not math.isfinite(b) or not math.isfinite(c):
        return "неизвестная ошибка"
    if a <= 0 or b <= 0 or c <= 0:
        return "не треугольник"
    if a + b <= c or a + c <= b or b + c <= a:
        return "не треугольник"
    if a == b == c:
        return "равносторонний"
    if a == b or a == c or b == c:
        return "равнобедренный"
    return "обычный"

def main():
    try:
        if len(sys.argv) != 4:
            print("неизвестная ошибка")
            return
        a = float(sys.argv[1])
        b = float(sys.argv[2])
        c = float(sys.argv[3])
    except Exception:
        print("неизвестная ошибка")
        return
    result = classify_triangle(a, b, c)
    print(result)

if __name__ == "__main__":
    main()