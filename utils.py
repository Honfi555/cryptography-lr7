"""
Дополнительные утилиты для EC-ElGamal
"""

from ec_elgamal import EllipticCurve, Point, generate_keys, get_secp256k1, get_p256
import json
import time


def save_keys_to_file(keys, filename: str = "ec_keys.json"):
    """Сохранение ключей в файл"""
    data = {
        "curve_name": keys.curve.name,
        "private_key": keys.private_key,
        "public_key": {
            "x": keys.public_key.x,
            "y": keys.public_key.y
        }
    }

    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

    print(f"Ключи сохранены в {filename}")


def load_keys_from_file(filename: str = "ec_keys.json"):
    """Загрузка ключей из файла"""
    with open(filename, 'r') as f:
        data = json.load(f)

    # Восстанавливаем кривую
    if data["curve_name"] == "secp256k1":
        curve = get_secp256k1()
    else:
        curve = get_p256()

    # Восстанавливаем ключи
    from ec_elgamal import ECElGamalKeys
    public_key = Point(data["public_key"]["x"], data["public_key"]["y"], curve)

    keys = ECElGamalKeys(curve, data["private_key"], public_key)

    print(f"Ключи загружены из {filename}")
    return keys


def benchmark_operations(curve_name: str = "secp256k1", iterations: int = 100):
    """Бенчмарк операций на эллиптической кривой"""
    print("=" * 80)
    print(f"Бенчмарк операций на кривой {curve_name}")
    print("=" * 80)

    # Выбираем кривую
    curve = get_secp256k1() if curve_name == "secp256k1" else get_p256()

    G = curve.G
    k = 123456789

    # 1. Скалярное умножение
    print(f"\n1. Скалярное умножение ({iterations} итераций)...")
    start = time.time()
    for _ in range(iterations):
        P = k * G
    scalar_mult_time = time.time() - start
    print(f"   Время: {scalar_mult_time:.4f} сек")
    print(f"   Среднее на операцию: {scalar_mult_time/iterations*1000:.2f} мс")

    # 2. Сложение точек
    print(f"\n2. Сложение точек ({iterations} итераций)...")
    P1 = 7 * G
    P2 = 11 * G
    start = time.time()
    for _ in range(iterations):
        P3 = P1 + P2
    addition_time = time.time() - start
    print(f"   Время: {addition_time:.4f} сек")
    print(f"   Среднее на операцию: {addition_time/iterations*1000:.2f} мс")

    # 3. Удвоение точки
    print(f"\n3. Удвоение точки ({iterations} итераций)...")
    start = time.time()
    for _ in range(iterations):
        P_double = P1 + P1
    doubling_time = time.time() - start
    print(f"   Время: {doubling_time:.4f} сек")
    print(f"   Среднее на операцию: {doubling_time/iterations*1000:.2f} мс")

    # 4. Генерация ключей
    print(f"\n4. Генерация ключей (10 итераций)...")
    start = time.time()
    for _ in range(10):
        keys = generate_keys(curve)
    keygen_time = time.time() - start
    print(f"   Время: {keygen_time:.4f} сек")
    print(f"   Среднее на генерацию: {keygen_time/10*1000:.2f} мс")

    print("\n" + "=" * 80)


def compare_curves():
    """Сравнение различных эллиптических кривых"""
    print("=" * 80)
    print("Сравнение эллиптических кривых")
    print("=" * 80)

    curves_info = [
        {
            "name": "secp256k1",
            "bits": 256,
            "usage": "Bitcoin, Ethereum",
            "equation": "y² = x³ + 7"
        },
        {
            "name": "P-256 (NIST)",
            "bits": 256,
            "usage": "TLS, SSH",
            "equation": "y² = x³ + ax + b"
        },
        {
            "name": "Curve25519",
            "bits": 256,
            "usage": "Signal, WhatsApp",
            "equation": "Montgomery curve"
        }
    ]

    print(f"\n{'Кривая':<20} {'Биты':<10} {'Использование':<25} {'Тип'}")
    print("-" * 80)
    for info in curves_info:
        print(f"{info['name']:<20} {info['bits']:<10} {info['usage']:<25} {info['equation']}")

    print("\n" + "=" * 80)
    print("Примечание:")
    print("  - Все перечисленные кривые обеспечивают ~128 бит безопасности")
    print("  - secp256k1: разработана для эффективности")
    print("  - P-256: стандарт NIST, широко поддерживается")
    print("  - Curve25519: оптимизирована для защиты от атак по сторонним каналам")
    print("=" * 80)


if __name__ == "__main__":
    # Запуск бенчмарков
    benchmark_operations("secp256k1", iterations=100)

    print("\n\n")

    # Сравнение кривых
    compare_curves()
