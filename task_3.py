import random

with open('numbers.txt', 'w') as f:
    for _ in range(100):
        f.write(str(random.randint(1, 1000)) + '\n')


def process_numbers(input_file, output_file):
    denominator = 73 ** 2 + 29  # 5329 + 29 = 5358

    with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
        for line in infile:
            try:
                number = int(line.strip())
            except ValueError:
                continue

            if number % 7 == 0:
                result = number * 100 / denominator
                outfile.write(f'{number} -> {result:.6f}\n')


process_numbers('numbers.txt', 'results.txt')
print("Обработка завершена. Результаты в файле 'results.txt'")


