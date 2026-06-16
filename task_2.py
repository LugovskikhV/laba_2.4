def cyclic_right_shift(byte_val, shift_bits=2):
    shift_bits = shift_bits % 8
    return ((byte_val >> shift_bits) | (byte_val << (8 - shift_bits))) & 0xFF


def cyclic_left_shift(byte_val, shift_bits=2):
    shift_bits = shift_bits % 8
    return ((byte_val << shift_bits) | (byte_val >> (8 - shift_bits))) & 0xFF


def encrypt_byte(byte_val, key):
    shifted = cyclic_right_shift(byte_val)
    encrypted = shifted ^ key
    return encrypted


def decrypt_byte(encrypted_byte, key):
    xor_result = encrypted_byte ^ key
    decrypted = cyclic_left_shift(xor_result)
    return decrypted


def encrypt_file(input_file, output_file, key):
    with open(input_file, 'rb') as f_in, open(output_file, 'wb') as f_out:
        while byte := f_in.read(1):
            byte_val = byte[0]
            encrypted_byte = encrypt_byte(byte_val, key)
            f_out.write(bytes([encrypted_byte]))


def decrypt_file(input_file, output_file, key):
    with open(input_file, 'rb') as f_in, open(output_file, 'wb') as f_out:
        while byte := f_in.read(1):
            encrypted_byte_val = byte[0]
            decrypted_byte = decrypt_byte(encrypted_byte_val, key)
            f_out.write(bytes([decrypted_byte]))


def main():
    import sys

    if len(sys.argv) != 5:
        print("Использование:")
        print("  Шифрование: python script.py encrypt <input_file> <output_file> <key>")
        print("  Дешифрование: python script.py decrypt <input_file> <output_file> <key>")
        sys.exit(1)

    mode = sys.argv[1]
    input_file = sys.argv[2]
    output_file = sys.argv[3]

    try:
        key = int(sys.argv[4])
        if not 0 <= key <= 255:
            raise ValueError("Ключ должен быть в диапазоне 0–255")
    except ValueError as e:
        print(f"Ошибка: {e}")
        sys.exit(1)

    if mode == 'encrypt':
        encrypt_file(input_file, output_file, key)
        print(f"Файл зашифрован: {output_file}")
    elif mode == 'decrypt':
        decrypt_file(input_file, output_file, key)
        print(f"Файл дешифрован: {output_file}")
    else:
        print("Неизвестный режим. Используйте 'encrypt' или 'decrypt'")
        sys.exit(1)


if __name__ == '__main__':
    main()


