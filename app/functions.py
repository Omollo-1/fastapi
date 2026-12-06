from math import pi


# Task One
def add(a, b):
    return a + b


# Task Two
def area_circle(r):
    return round(pi * r * r)


# Task Three
def add_all_nums(*args):
    sum = 0
    for number in args:
        sum += number
    return sum


# Task Four
def celsius_to_fahrenheit(c):
    return (c * 9 / 5) + 32


# Task Five
def check_season(month):
    month = month.strip().title()[:3]
    if month in ("Jan", "Feb", "Mar"):
        return "Summer"
    if month in ("Apr", "May", "Jun"):
        return "Autumn"
    if month in ("Jul", "Aug", "Sep"):
        return "Spring"
    if month in ("Oct", "Nov", "Dec"):
        return "Winter"
    raise ValueError("Month must be a valid month name")

def calculate_slope(point_a, point_b):
    x1, y1 = point_a
    x2, y2 = point_b
    if x2 - x1 == 0:
        raise ValueError("Slope is undefined for a vertical line")
    return (y2 - y1) / (x2 - x1)


if __name__ == "__main__":
    print(add(12, 11))
    print(area_circle(3.5))
    print(add_all_nums(1, 2, 3, 4))
    print(celsius_to_fahrenheit(32))
    print(check_season("Dec"))
    print(calculate_slope((3,4), (8,12)))