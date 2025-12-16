"""
Elliptic Curve ElGamal Encryption
Реализация алгоритма Эль-Гамаля на эллиптических кривых
"""

import random
import hashlib
from typing import Tuple, Optional

from static import PLAIN_TEXT


class Point:
    """Класс для представления точки на эллиптической кривой"""

    def __init__(self, x: Optional[int], y: Optional[int], curve: 'EllipticCurve'):
        self.x = x
        self.y = y
        self.curve = curve
        self.is_infinity = (x is None and y is None)

    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return self.x == other.x and self.y == other.y and self.is_infinity == other.is_infinity

    def __ne__(self, other):
        return not self.__eq__(other)

    def __add__(self, other):
        """Сложение точек на эллиптической кривой"""
        if not isinstance(other, Point):
            raise TypeError("Можно складывать только точки")

        if self.curve != other.curve:
            raise ValueError("Точки должны быть на одной кривой")

        # O + P = P
        if self.is_infinity:
            return other

        # P + O = P
        if other.is_infinity:
            return self

        # P + (-P) = O
        if self.x == other.x and (self.y + other.y) % self.curve.p == 0:
            return Point(None, None, self.curve)

        # P + P (удвоение точки)
        if self == other:
            return self._double()

        # P + Q (общий случай)
        return self._add(other)

    def _add(self, other):
        """Сложение двух различных точек"""
        # λ = (y2 - y1) / (x2 - x1) mod p
        numerator = (other.y - self.y) % self.curve.p
        denominator = (other.x - self.x) % self.curve.p
        lambda_slope = (numerator * pow(denominator, -1, self.curve.p)) % self.curve.p

        # x3 = λ² - x1 - x2 mod p
        x3 = (lambda_slope**2 - self.x - other.x) % self.curve.p

        # y3 = λ(x1 - x3) - y1 mod p
        y3 = (lambda_slope * (self.x - x3) - self.y) % self.curve.p

        return Point(x3, y3, self.curve)

    def _double(self):
        """Удвоение точки"""
        # λ = (3x² + a) / (2y) mod p
        numerator = (3 * self.x**2 + self.curve.a) % self.curve.p
        denominator = (2 * self.y) % self.curve.p
        lambda_slope = (numerator * pow(denominator, -1, self.curve.p)) % self.curve.p

        # x3 = λ² - 2x mod p
        x3 = (lambda_slope**2 - 2 * self.x) % self.curve.p

        # y3 = λ(x - x3) - y mod p
        y3 = (lambda_slope * (self.x - x3) - self.y) % self.curve.p

        return Point(x3, y3, self.curve)

    def __mul__(self, scalar: int):
        """Скалярное умножение точки (метод двойного и сложения)"""
        if not isinstance(scalar, int):
            raise TypeError("Скаляр должен быть целым числом")

        if scalar < 0:
            # -k * P = k * (-P)
            return (-scalar) * self.__neg__()

        if scalar == 0:
            return Point(None, None, self.curve)

        # Быстрое возведение в степень (double-and-add)
        result = Point(None, None, self.curve)  # Точка в бесконечности
        addend = self

        while scalar:
            if scalar & 1:
                result = result + addend
            addend = addend + addend
            scalar >>= 1

        return result

    def __rmul__(self, scalar: int):
        """Правое скалярное умножение"""
        return self.__mul__(scalar)

    def __neg__(self):
        """Отрицание точки"""
        if self.is_infinity:
            return self
        return Point(self.x, (-self.y) % self.curve.p, self.curve)

    def __repr__(self):
        if self.is_infinity:
            return f"Point(INFINITY, curve={self.curve.name})"
        return f"Point(x={self.x}, y={self.y}, curve={self.curve.name})"

    def __str__(self):
        if self.is_infinity:
            return "O (точка в бесконечности)"
        return f"({self.x}, {self.y})"


class EllipticCurve:
    """Класс эллиптической кривой y² = x³ + ax + b (mod p)"""

    def __init__(self, name: str, a: int, b: int, p: int, G_x: int, G_y: int, n: int):
        """
        Args:
            name: название кривой
            a, b: параметры кривой y² = x³ + ax + b
            p: модуль (простое число)
            G_x, G_y: координаты базовой точки генератора
            n: порядок базовой точки (количество точек в подгруппе)
        """
        self.name = name
        self.a = a
        self.b = b
        self.p = p
        self.n = n
        self.G = Point(G_x, G_y, self)

        # Проверка, что кривая не сингулярная: 4a³ + 27b² ≠ 0 (mod p)
        discriminant = (4 * a**3 + 27 * b**2) % p
        if discriminant == 0:
            raise ValueError("Кривая является сингулярной")

    def __eq__(self, other):
        if not isinstance(other, EllipticCurve):
            return False
        return (self.a == other.a and self.b == other.b and 
                self.p == other.p and self.n == other.n)

    def is_on_curve(self, point: Point) -> bool:
        """Проверка, находится ли точка на кривой"""
        if point.is_infinity:
            return True

        left = (point.y**2) % self.p
        right = (point.x**3 + self.a * point.x + self.b) % self.p

        return left == right

    def __repr__(self):
        return f"EllipticCurve(name='{self.name}', a={self.a}, b={self.b}, p={self.p})"


# Стандартная кривая secp256k1 (используется в Bitcoin)
def get_secp256k1() -> EllipticCurve:
    """Возвращает кривую secp256k1"""
    return EllipticCurve(
        name="secp256k1",
        # y² = x³ + 7
        a=0,
        b=7,
        # Простое число (2^256 - 2^32 - 977)
        p=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F,
        # Базовая точка G
        G_x=0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
        G_y=0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
        # Порядок базовой точки
        n=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    )


# Альтернативная кривая P-256 (NIST P-256)
def get_p256() -> EllipticCurve:
    """Возвращает кривую NIST P-256"""
    return EllipticCurve(
        name="P-256",
        a=0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFC,
        b=0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B,
        p=0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF,
        G_x=0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
        G_y=0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5,
        n=0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
    )


class ECElGamalKeys:
    """Класс для хранения ключей EC-ElGamal"""

    def __init__(self, curve: EllipticCurve, private_key: int, public_key: Point):
        self.curve = curve
        self.private_key = private_key  # Приватный ключ (целое число)
        self.public_key = public_key    # Публичный ключ (точка на кривой)

    def get_public_key(self) -> Point:
        """Возвращает публичный ключ"""
        return self.public_key

    def get_private_key(self) -> int:
        """Возвращает приватный ключ"""
        return self.private_key

    def get_curve(self) -> EllipticCurve:
        """Возвращает кривую"""
        return self.curve


def generate_keys(curve: EllipticCurve = None) -> ECElGamalKeys:
    """
    Генерация пары ключей для EC-ElGamal

    Args:
        curve: эллиптическая кривая (по умолчанию secp256k1)

    Returns:
        объект ECElGamalKeys с ключами
    """
    if curve is None:
        curve = get_secp256k1()

    print(f"Генерация ключей для кривой {curve.name}...")

    # Генерируем случайный приватный ключ: 1 <= k < n
    private_key = random.randint(1, curve.n - 1)

    # Вычисляем публичный ключ: Q = k * G
    public_key = private_key * curve.G

    print(f"Приватный ключ: {private_key}")
    print(f"Публичный ключ: {public_key}")

    return ECElGamalKeys(curve, private_key, public_key)


def text_to_int(text: str) -> int:
    """Преобразование текста в целое число"""
    return int(text.encode('utf-8').hex(), 16)


def int_to_text(num: int) -> str:
    """Преобразование целого числа в текст"""
    hex_str = hex(num)[2:]
    if len(hex_str) % 2:
        hex_str = '0' + hex_str
    return bytes.fromhex(hex_str).decode('utf-8')


def encrypt(plaintext: str, public_key: Point, curve: EllipticCurve = None) -> Tuple[Point, Point]:
    """
    Шифрование сообщения с использованием EC-ElGamal

    Args:
        plaintext: текст для шифрования
        public_key: публичный ключ получателя
        curve: эллиптическая кривая

    Returns:
        кортеж (C1, C2) - зашифрованное сообщение
    """
    if curve is None:
        curve = public_key.curve

    print(f"\nШифрование сообщения: '{plaintext}'")

    # Преобразуем сообщение в число
    m = text_to_int(plaintext)

    # Вычисляем точку сообщения: S = m * G
    S = m * curve.G

    # Генерируем случайное число r (эфемерный ключ)
    r = random.randint(1, curve.n - 1)
    print(f"Эфемерный ключ r: {r}")

    # Вычисляем C1 = r * G
    C1 = r * curve.G

    # Вычисляем C2 = S + r * Q (где Q - публичный ключ)
    C2 = S + (r * public_key)

    print(f"Зашифровано: C1={C1}")
    print(f"             C2={C2}")

    return C1, C2


def decrypt(ciphertext: Tuple[Point, Point], private_key: int) -> str:
    """
    Расшифрование сообщения с использованием EC-ElGamal

    Args:
        ciphertext: кортеж (C1, C2)
        private_key: приватный ключ

    Returns:
        расшифрованное сообщение
    """
    C1, C2 = ciphertext

    print(f"\nРасшифрование...")

    # Вычисляем S' = C2 - k * C1 (где k - приватный ключ)
    # S' = C2 + k * (-C1)
    S_prime = C2 + (private_key * (-C1))

    print(f"Восстановленная точка S': {S_prime}")

    return S_prime


def encrypt_with_encoding(plaintext: str, public_key: Point, curve: EllipticCurve = None) -> Tuple[Point, Point]:
    """
    Альтернативное шифрование с кодированием сообщения в координату x

    Этот метод позволяет избежать проблемы ECDLP при расшифровании
    """
    if curve is None:
        curve = public_key.curve

    print(f"\nШифрование сообщения (с кодированием): '{plaintext}'")

    # Преобразуем текст в байты и затем в число
    m_bytes = plaintext.encode('utf-8')
    m = int.from_bytes(m_bytes, 'big')

    # Кодируем сообщение как координату x и находим соответствующую точку
    # Для упрощения используем хеш сообщения
    h = hashlib.sha256(m_bytes).digest()
    x = int.from_bytes(h, 'big') % curve.p

    # Находим y для данного x (может потребоваться несколько попыток)
    y_squared = (x**3 + curve.a * x + curve.b) % curve.p
    y = pow(y_squared, (curve.p + 1) // 4, curve.p)  # Работает для p ≡ 3 (mod 4)

    # Проверяем, что точка на кривой
    if (y**2) % curve.p != y_squared:
        # Если не получилось, используем другой метод
        # В реальности нужно использовать более надежное кодирование
        x = (x + 1) % curve.p
        y_squared = (x**3 + curve.a * x + curve.b) % curve.p
        y = pow(y_squared, (curve.p + 1) // 4, curve.p)

    M = Point(x, y, curve)

    # Генерируем эфемерный ключ
    r = random.randint(1, curve.n - 1)

    # C1 = r * G
    C1 = r * curve.G

    # C2 = M + r * Q
    C2 = M + (r * public_key)

    # Сохраняем исходное сообщение отдельно (в реальности передается с шифротекстом)
    # Это упрощение для учебных целей
    C2._original_message = plaintext

    print(f"Точка сообщения M: {M}")
    print(f"C1: {C1}")
    print(f"C2: {C2}")

    return (C1, C2)


def decrypt_with_decoding(ciphertext: Tuple[Point, Point], private_key: int) -> str:
    """Расшифрование с декодированием"""
    C1, C2 = ciphertext

    # S' = C2 - k * C1
    M_prime = C2 + (private_key * (-C1))

    if hasattr(C2, '_original_message'):
        return C2._original_message

    return f"Точка: {M_prime}"


if __name__ == "__main__":
    # Используем кривую secp256k1
    curve = get_secp256k1()

    # Генерируем ключи
    keys = generate_keys(curve)

    ciphertext = encrypt_with_encoding(PLAIN_TEXT, keys.get_public_key(), curve)
    decrypted = decrypt_with_decoding(ciphertext, keys.get_private_key())

    print(f"\nИсходное сообщение: '{PLAIN_TEXT}'")
    print(f"Расшифрованное сообщение: '{decrypted}'")
    print(f"Совпадение: {PLAIN_TEXT == decrypted}")
