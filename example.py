"""
Примеры использования Elliptic Curve ElGamal
"""

from ec_elgamal import (
    generate_keys,
    encrypt_with_encoding,
    decrypt_with_decoding,
    get_secp256k1,
    get_p256
)
from static import CURVE_NAME, SECRET_MESSAGE


def main():
    print("=" * 80)
    print("Elliptic Curve ElGamal - Примеры использования")
    print("=" * 80)

    # 1. Выбор кривой
    print(f"\n1. Выбор эллиптической кривой: {CURVE_NAME}")

    if CURVE_NAME == "secp256k1":
        curve = get_secp256k1()
        print("   Кривая: secp256k1 (используется в Bitcoin)")
        print("   Уравнение: y² = x³ + 7")
    else:
        curve = get_p256()
        print("   Кривая: NIST P-256")

    print(f"   Модуль p: {curve.p}")
    print(f"   Порядок n: {curve.n}")
    print(f"   Базовая точка G: ({curve.G.x}, {curve.G.y})")

    # 2. Генерация ключей
    print(f"\n2. Генерация ключевой пары...")
    keys = generate_keys(curve)

    private_key = keys.get_private_key()
    public_key = keys.get_public_key()

    print(f"\n   Приватный ключ k: {private_key}")
    print(f"   Публичный ключ Q:")
    print(f"     x: {public_key.x}")
    print(f"     y: {public_key.y}")

    # 3. Шифрование
    print(f"\n3. Шифрование сообщения...")
    message = SECRET_MESSAGE
    print(f"   Исходное сообщение: '{message}'")

    ciphertext = encrypt_with_encoding(message, public_key, curve)
    C1, C2 = ciphertext

    print(f"\n   Шифротекст:")
    print(f"   C1 (r·G):")
    print(f"     x: {C1.x}")
    print(f"     y: {C1.y}")
    print(f"   C2 (M + r·Q):")
    print(f"     x: {C2.x}")
    print(f"     y: {C2.y}")

    # 4. Расшифрование
    print(f"\n4. Расшифрование...")
    decrypted_message = decrypt_with_decoding(ciphertext, private_key)

    print(f"   Расшифрованное сообщение: '{decrypted_message}'")

    # 5. Проверка
    print(f"\n5. Проверка корректности:")
    print(f"   Исходное:        '{message}'")
    print(f"   Расшифрованное:  '{decrypted_message}'")
    print(f"   Совпадение: {'✓ ДА' if message == decrypted_message else '✗ НЕТ'}")

    # 6. Демонстрация операций с точками
    print(f"\n{'=' * 80}")
    print("6. Демонстрация операций с точками на эллиптической кривой:")
    print("=" * 80)

    G = curve.G
    print(f"\n   Базовая точка G: {G}")
    print(f"   2G = G + G: {2 * G}")
    print(f"   3G = 2G + G: {3 * G}")
    print(f"   5G: {5 * G}")

    # Проверка коммутативности
    P1 = 7 * G
    P2 = 11 * G
    print(f"\n   Проверка коммутативности:")
    print(f"   (7·G) + (11·G) = {P1 + P2}")
    print(f"   18·G = {18 * G}")
    print(f"   Равны: {P1 + P2 == 18 * G}")

    # 7. Сравнение размеров ключей
    print(f"\n{'=' * 80}")
    print("7. Преимущества ECC:")
    print("=" * 80)
    print("   - 256-битный ключ ECC ≈ 3072-битному ключу RSA")
    print("   - Более быстрые операции")
    print("   - Меньший размер подписей и шифротекстов")
    print("   - Используется в Bitcoin, TLS, SSH")

    print(f"\n{'=' * 80}")
    print("Демонстрация завершена успешно!")
    print("=" * 80)


if __name__ == "__main__":
    main()
