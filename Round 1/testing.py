from itertools import cycle

buckets = [[] for i in range(100000)]


word = cycle([l for l in "RITANGLE"])
index = 0
while True:
    index += 90

    try:
        buckets[index - 1].append(next(word))
    except IndexError:
        break



def gen_triangle(n):
    return (n * (n + 1))/2

word = cycle([l for l in "TRIANGLE"])
index = 0
while True:
    index += 1

    try:
        buckets[int(gen_triangle(index))- 1].append(next(word))
    except IndexError:
        break

for i, b in enumerate(buckets):
    if len(b) > 1 and b[0] == b[1]:
        print(i + 1, b)
        break