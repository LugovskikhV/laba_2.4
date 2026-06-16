import struct

filename = 'sensor_data.bin'

try:
    with open(filename, 'rb') as f:
        SIGNATURE_SIZE = 4
        VERSION_SIZE = 2
        COUNT_SIZE = 4
        TIMESTAMP_SIZE = 8
        ID_SIZE = 2
        TEMP_SIZE = 2
        FLAG_SIZE = 1
        RECORD_SIZE = TIMESTAMP_SIZE + ID_SIZE + TEMP_SIZE + FLAG_SIZE

        signature = f.read(SIGNATURE_SIZE)
        if signature != b'DATA':
            print("Некорректная сигнатура файла.")
            exit()

        version_bytes = f.read(VERSION_SIZE)
        version = struct.unpack('<H', version_bytes)[0]

        count_bytes = f.read(COUNT_SIZE)
        record_count = struct.unpack('<I', count_bytes)[0]

        if record_count == 0:
            print("Файл не содержит записей")
            exit()

        print(f"Версия файла: {version}")
        print(f"Количество записей: {record_count}")

        total_temp = 0
        active_flags_count = 0

        for i in range(record_count):
            record_bytes = f.read(RECORD_SIZE)
            if len(record_bytes) < RECORD_SIZE:
                print("Недостаточно данных для всей записи.")
                break

            timestamp, ID, temp_raw, flag = struct.unpack('<QIHb', record_bytes)
            temperature = temp_raw / 100
            total_temp += temperature

            if flag & 0x01:
                active_flags_count += 1

        if record_count > 0:
            avg_temp = total_temp / record_count
        else:
            avg_temp = 0

        print(f"Средняя температура: {avg_temp:.2f}°C")
        print(f"Количество активных флагов: {active_flags_count}")

except FileNotFoundError:
    print("Файл не найден")
except struct.error:
    print("Ошибка распаковки данных")
except Exception as e:
    print(f"Произошла ошибка: {str(e)}")