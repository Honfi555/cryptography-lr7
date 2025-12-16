"""
Тесты для Elliptic Curve ElGamal
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ec_elgamal import (
    Point,
    get_secp256k1,
    get_p256,
    generate_keys,
    encrypt_with_encoding,
    decrypt_with_decoding
)


def test_point_addition():
    """Тест сложения точек"""
    print("Тест: Сложение точек на эллиптической кривой...")

    curve = get_secp256k1()
    G = curve.G

    # Тест 1: O + P = P
    O = Point(None, None, curve)
    assert O + G == G

    # Тест 2: P + O = P
    assert G + O == G

    # Тест 3: P + (-P) = O
    neg_G = -G
    result = G + neg_G
    assert result.is_infinity

    # Тест 4: Коммутативность
    P1 = 7 * G
    P2 = 11 * G
    assert P1 + P2 == P2 + P1

    # Тест 5: Ассоциативность
    P3 = 13 * G
    assert (P1 + P2) + P3 == P1 + (P2 + P3)

    print("✓ Тест пройден")


def test_scalar_multiplication():
    """Тест скалярного умножения"""
    print("Тест: Скалярное умножение...")

    curve = get_secp256k1()
    G = curve.G

    # Тест 1: 0 * G = O
    result = 0 * G
    assert result.is_infinity

    # Тест 2: 1 * G = G
    assert 1 * G == G

    # Тест 3: 2 * G = G + G
    assert 2 * G == G + G

    # Тест 4: 3 * G = 2G + G
    assert 3 * G == (2 * G) + G

    # Тест 5: Дистрибутивность
    k1, k2 = 7, 11
    assert (k1 + k2) * G == k1 * G + k2 * G

    # Тест 6: Ассоциативность
    assert (k1 * k2) * G == k1 * (k2 * G)

    print("✓ Тест пройден")


def test_point_on_curve():
    """Тест проверки точки на кривой"""
    print("Тест: Проверка точек на кривой...")

    curve = get_secp256k1()
    G = curve.G

    # Тест 1: Базовая точка на кривой
    assert curve.is_on_curve(G)

    # Тест 2: Сгенерированные точки на кривой
    for k in [2, 3, 5, 7, 11, 100]:
        P = k * G
        assert curve.is_on_curve(P)

    # Тест 3: Точка в бесконечности на кривой
    O = Point(None, None, curve)
    assert curve.is_on_curve(O)

    print("✓ Тест пройден")


def test_key_generation():
    """Тест генерации ключей"""
    print("Тест: Генерация ключей...")

    curve = get_secp256k1()

    # Генерируем несколько пар ключей
    for _ in range(5):
        keys = generate_keys(curve)

        # Проверяем, что приватный ключ в допустимом диапазоне
        assert 1 <= keys.private_key < curve.n

        # Проверяем, что публичный ключ на кривой
        assert curve.is_on_curve(keys.public_key)

        # Проверяем связь: Q = k * G
        expected_public = keys.private_key * curve.G
        assert keys.public_key == expected_public

    print("✓ Тест пройден")


def test_encryption_decryption():
    """Тест шифрования и расшифрования"""
    print("Тест: Шифрование и расшифрование...")

    curve = get_secp256k1()

    # Генерируем ключи
    keys = generate_keys(curve)

    # Тестовые сообщения
    messages = [
        "Hi",
        "Hello",
        "Test123",
        "Crypto!",
    ]

    for message in messages:
        # Шифруем
        ciphertext = encrypt_with_encoding(message, keys.public_key, curve)

        # Расшифровываем
        decrypted = decrypt_with_decoding(ciphertext, keys.private_key)

        # Проверяем
        assert message == decrypted, f"Ошибка: '{message}' != '{decrypted}'"

    print("✓ Тест пройден")


def test_different_curves():
    """Тест работы с разными кривыми"""
    print("Тест: Работа с разными кривыми...")

    curves = [get_secp256k1(), get_p256()]
    curve_names = ["secp256k1", "P-256"]

    for curve, name in zip(curves, curve_names):
        print(f"  Тестирование кривой {name}...")

        # Генерация ключей
        keys = generate_keys(curve)

        # Шифрование/расшифрование
        message = "Test"
        ciphertext = encrypt_with_encoding(message, keys.public_key, curve)
        decrypted = decrypt_with_decoding(ciphertext, keys.private_key)

        assert message == decrypted

    print("✓ Тест пройден")


def test_probabilistic_encryption():
    """Тест вероятностного шифрования"""
    print("Тест: Вероятностное шифрование...")

    curve = get_secp256k1()
    keys = generate_keys(curve)

    message = "Same message"

    # Шифруем одно и то же сообщение дважды
    c1_a, c2_a = encrypt_with_encoding(message, keys.public_key, curve)
    c1_b, c2_b = encrypt_with_encoding(message, keys.public_key, curve)

    # Шифротексты должны отличаться (из-за случайного r)
    assert (c1_a != c1_b) or (c2_a != c2_b), "Шифротексты не должны совпадать"

    # Но оба должны расшифровываться в одно и то же
    dec_a = decrypt_with_decoding((c1_a, c2_a), keys.private_key)
    dec_b = decrypt_with_decoding((c1_b, c2_b), keys.private_key)

    assert dec_a == dec_b == message

    print("✓ Тест пройден")


def run_all_tests():
    """Запуск всех тестов"""
    print("=" * 80)
    print("Запуск тестов Elliptic Curve ElGamal")
    print("=" * 80)
    print()

    tests = [
        test_point_addition,
        test_scalar_multiplication,
        test_point_on_curve,
        test_key_generation,
        test_encryption_decryption,
        test_different_curves,
        test_probabilistic_encryption,
    ]

    passed = 0
    failed = 0

    for test_func in tests:
        try:
            test_func()
            passed += 1
            print()
        except AssertionError as e:
            print(f"✗ Тест провален: {e}")
            failed += 1
            print()
        except Exception as e:
            print(f"✗ Ошибка в тесте: {e}")
            failed += 1
            print()

    print("=" * 80)
    print(f"Результаты: {passed} пройдено, {failed} провалено")
    print("=" * 80)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
