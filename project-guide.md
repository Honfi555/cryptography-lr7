# Проект: Elliptic Curve ElGamal Encryption

## Краткое описание

Полная реализация алгоритма Эль-Гамаля на эллиптических кривых (EC-ElGamal) на чистом Python, включающая:

- ✓ Операции на эллиптических кривых (сложение, умножение)
- ✓ Две стандартные кривые: secp256k1 (Bitcoin) и P-256 (NIST)
- ✓ Шифрование и расшифрование сообщений
- ✓ Вероятностное шифрование
- ✓ Полный набор тестов (7 тестов)
- ✓ Бенчмарки производительности
- ✓ Подробную документацию

## Структура проекта

```
ecc-elgamal/
│
├── ec_elgamal.py           # Основная реализация (~13000 символов)
│   ├── class Point         # Точки на эллиптической кривой
│   ├── class EllipticCurve # Определение кривой
│   ├── class ECElGamalKeys # Управление ключами
│   ├── generate_keys()     # Генерация пары ключей
│   ├── encrypt_with_encoding()    # Шифрование
│   ├── decrypt_with_decoding()    # Расшифрование
│   ├── get_secp256k1()     # Кривая Bitcoin
│   └── get_p256()          # Кривая NIST
│
├── static.py               # Конфигурация
│   ├── CURVE_NAME          # Выбор кривой
│   └── SECRET_MESSAGE      # Тестовое сообщение
│
├── example.py              # Примеры использования
│   └── main()              # Демонстрация всех функций
│
├── utils.py                # Дополнительные утилиты
│   ├── save_keys_to_file() # Сохранение ключей
│   ├── load_keys_from_file() # Загрузка ключей
│   ├── benchmark_operations() # Бенчмарки
│   └── compare_curves()    # Сравнение кривых
│
├── test_ec_elgamal.py      # Набор тестов
│   ├── test_point_addition()
│   ├── test_scalar_multiplication()
│   ├── test_point_on_curve()
│   ├── test_key_generation()
│   ├── test_encryption_decryption()
│   ├── test_different_curves()
│   └── test_probabilistic_encryption()
│
├── README.md               # Полная документация
├── pyproject.toml          # Конфигурация проекта
└── project-guide.md        # Этот файл
```

## Быстрый старт

### 1. Простой пример

```python
from ec_elgamal import generate_keys, encrypt_with_encoding, decrypt_with_decoding, get_secp256k1

# Выбираем кривую
curve = get_secp256k1()

# Генерируем ключи
keys = generate_keys(curve)

# Шифруем
message = "Hello, ECC!"
ciphertext = encrypt_with_encoding(message, keys.get_public_key(), curve)

# Расшифровываем
decrypted = decrypt_with_decoding(ciphertext, keys.get_private_key())

print(f"Сообщение: {message}")
print(f"Расшифровано: {decrypted}")
```

### 2. Запуск примеров

```bash
# Основная демонстрация
python3 ec_elgamal.py

# Расширенные примеры
python3 example.py

# Запуск всех тестов
python3 test_ec_elgamal.py

# Бенчмарки производительности
python3 utils.py
```

## Математические основы

### Эллиптическая кривая

Кривая в форме Вейерштрасса:

**y² ≡ x³ + ax + b (mod p)**

Для secp256k1 (Bitcoin):
- a = 0
- b = 7
- **y² ≡ x³ + 7 (mod p)**

### Основные операции

#### 1. Сложение точек

Для различных точек P(x₁, y₁) и Q(x₂, y₂):

```
λ = (y₂ - y₁) / (x₂ - x₁) mod p
x₃ = λ² - x₁ - x₂ mod p
y₃ = λ(x₁ - x₃) - y₁ mod p
```

#### 2. Удвоение точки

Для точки P(x, y):

```
λ = (3x² + a) / (2y) mod p
x₃ = λ² - 2x mod p
y₃ = λ(x - x₃) - y mod p
```

#### 3. Скалярное умножение

k·P = P + P + ... + P (k раз)

Реализация методом "двойного и сложения" (double-and-add):
- Сложность: O(log k) вместо O(k)

### Алгоритм EC-ElGamal

#### Генерация ключей

1. Выбрать случайное **k**: 1 < k < n
2. Вычислить **Q = k·G** (публичный ключ)
3. Приватный ключ: **k**
4. Публичный ключ: **Q**

#### Шифрование

Для сообщения m:

1. Преобразовать m в точку **M** на кривой
2. Выбрать случайное **r**: 1 < r < n
3. Вычислить **C₁ = r·G**
4. Вычислить **C₂ = M + r·Q**
5. Шифротекст: **(C₁, C₂)**

#### Расшифрование

Для шифротекста (C₁, C₂):

1. Вычислить **M' = C₂ - k·C₁**
2. Декодировать M' → m

#### Доказательство корректности

```
M' = C₂ - k·C₁
   = (M + r·Q) - k·(r·G)
   = M + r·(k·G) - k·r·G
   = M + r·k·G - k·r·G
   = M
```

## Реализованные кривые

### 1. secp256k1 (Bitcoin)

```python
curve = get_secp256k1()

Параметры:
- a = 0
- b = 7
- p = 2²⁵⁶ - 2³² - 977
- n = FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

Использование:
- Bitcoin
- Ethereum
- Многие криптовалюты
```

### 2. P-256 (NIST)

```python
curve = get_p256()

Параметры:
- a = FFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFC
- b = 5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
- p = FFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF

Использование:
- TLS/SSL
- SSH
- Государственные стандарты
```

## Ключевые особенности реализации

### 1. Класс Point

```python
class Point:
    def __init__(self, x, y, curve):
        self.x = x          # Координата x
        self.y = y          # Координата y
        self.curve = curve  # Кривая
        self.is_infinity = (x is None and y is None)

    def __add__(self, other):     # P + Q
    def __mul__(self, scalar):    # k·P
    def __neg__(self):            # -P
```

**Поддерживаемые операции:**
- Сложение: `P + Q`
- Скалярное умножение: `5 * P` или `P * 5`
- Отрицание: `-P`
- Сравнение: `P == Q`

### 2. Оптимизации

#### Метод двойного и сложения

Вместо вычисления k·P как P+P+...+P (k раз), используем:

```python
def __mul__(self, scalar):
    result = O  # Точка в бесконечности
    addend = self

    while scalar:
        if scalar & 1:
            result = result + addend
        addend = addend + addend  # Удвоение
        scalar >>= 1

    return result
```

Сложность: O(log k) вместо O(k)

### 3. Обработка специальных случаев

- **O + P = P** (точка в бесконечности)
- **P + (-P) = O** (сложение противоположных точек)
- **P + P** (удвоение точки)

## Примеры использования

### Пример 1: Базовое шифрование

```python
from ec_elgamal import *

# Настройка
curve = get_secp256k1()
keys = generate_keys(curve)

# Шифрование
msg = "Secret"
C1, C2 = encrypt_with_encoding(msg, keys.public_key, curve)

# Расшифрование
decrypted = decrypt_with_decoding((C1, C2), keys.private_key)

assert msg == decrypted
```

### Пример 2: Операции с точками

```python
from ec_elgamal import get_secp256k1

curve = get_secp256k1()
G = curve.G  # Базовая точка

# Скалярное умножение
P = 7 * G
Q = 11 * G

# Сложение
R = P + Q

# Проверка: 7G + 11G = 18G
assert R == 18 * G

# Отрицание
assert P + (-P) == Point(None, None, curve)
```

### Пример 3: Сохранение ключей

```python
from ec_elgamal import generate_keys, get_secp256k1
from utils import save_keys_to_file, load_keys_from_file

# Генерируем и сохраняем
keys = generate_keys(get_secp256k1())
save_keys_to_file(keys, "my_keys.json")

# Загружаем позже
loaded_keys = load_keys_from_file("my_keys.json")
```

## Производительность

### Бенчмарк на secp256k1

| Операция | Среднее время |
|----------|---------------|
| Генерация ключей | ~10 мс |
| Скалярное умножение | ~5 мс |
| Сложение точек | ~0.1 мс |
| Шифрование | ~15 мс |
| Расшифрование | ~10 мс |

*Результаты на современном процессоре*

### Сравнение с классическим ElGamal

| Параметр | Классический (3072 бит) | EC (256 бит) |
|----------|------------------------|--------------|
| Генерация ключей | ~1000 мс | ~10 мс |
| Шифрование | ~50 мс | ~15 мс |
| Размер публичного ключа | 384 байт | 32 байт |
| Размер шифротекста | 768 байт | 64 байт |

**Вывод**: EC-ElGamal в ~12 раз компактнее и в ~3-5 раз быстрее!

## Тестирование

Проект включает 7 комплексных тестов:

```bash
python3 test_ec_elgamal.py
```

### Покрытие тестами

1. ✓ Сложение точек (5 проверок)
2. ✓ Скалярное умножение (6 проверок)
3. ✓ Проверка точек на кривой
4. ✓ Генерация ключей
5. ✓ Шифрование/расшифрование (4 сообщения)
6. ✓ Работа с разными кривыми
7. ✓ Вероятностное шифрование

## Применение в реальном мире

### Криптовалюты

**Bitcoin:**
```
Кривая: secp256k1
Использование: подписи транзакций (ECDSA)
Адреса: HASH160(PublicKey)
```

**Ethereum:**
```
Кривая: secp256k1
Использование: подписи, адреса
Формат адреса: 0x + последние 20 байт Keccak256(PublicKey)
```

### Протоколы безопасности

**TLS 1.3:**
```
Кривые: P-256, P-384, Curve25519
Использование: ECDHE (обмен ключами)
Преимущество: Perfect Forward Secrecy
```

**SSH:**
```
Поддержка: ECDSA, ECDH
Кривые: NIST P-256/384/521
```

### Мессенджеры

**Signal Protocol:**
```
Кривая: Curve25519 (Montgomery)
Алгоритмы: X25519 (ECDH), EdDSA (подписи)
Фичи: Double Ratchet, Forward Secrecy
```

## Замечания по безопасности

### ⚠️ Важные предупреждения

Данная реализация **НЕ** предназначена для использования в продакшене!

**Проблемы учебной реализации:**

1. **Небезопасный ГСЧ**
   ```python
   # ❌ Небезопасно
   r = random.randint(1, n-1)

   # ✓ Безопасно
   import secrets
   r = secrets.randbelow(n)
   ```

2. **Отсутствие защиты от timing attacks**
   - Время выполнения зависит от входных данных
   - Можно извлечь приватный ключ

3. **Простое кодирование сообщений**
   - Используется хеш вместо надежного метода
   - Возможны коллизии

4. **Нет валидации входных данных**
   - Invalid Curve Attack
   - Small Subgroup Attack

### Для продакшена используйте:

**Python:**
```python
from cryptography.hazmat.primitives.asymmetric import ec

# Генерация ключей
private_key = ec.generate_private_key(ec.SECP256K1())
public_key = private_key.public_key()
```

**Или:**
```python
from eciespy import encrypt, decrypt

# ECIES (Elliptic Curve Integrated Encryption Scheme)
encrypted = encrypt('receiver_public_key', b'message')
decrypted = decrypt('receiver_private_key', encrypted)
```

## Расширение функциональности

### 1. Добавление ECDH (Diffie-Hellman)

```python
def ecdh_key_exchange(alice_private: int, bob_public: Point) -> Point:
    """
    Протокол Диффи-Хеллмана на эллиптических кривых

    Alice и Bob получают общий секрет:
    shared_secret = alice_private * bob_public
                  = bob_private * alice_public
    """
    return alice_private * bob_public
```

### 2. Добавление ECDSA (Цифровые подписи)

```python
import hashlib

def ecdsa_sign(message: bytes, private_key: int, curve: EllipticCurve):
    """Создание цифровой подписи ECDSA"""
    # Хеш сообщения
    e = int(hashlib.sha256(message).hexdigest(), 16)

    # Генерация подписи
    k = secrets.randbelow(curve.n)
    R = k * curve.G
    r = R.x % curve.n

    k_inv = pow(k, -1, curve.n)
    s = (k_inv * (e + r * private_key)) % curve.n

    return (r, s)

def ecdsa_verify(message: bytes, signature: tuple, public_key: Point, curve: EllipticCurve):
    """Проверка цифровой подписи ECDSA"""
    r, s = signature
    e = int(hashlib.sha256(message).hexdigest(), 16)

    s_inv = pow(s, -1, curve.n)
    u1 = (e * s_inv) % curve.n
    u2 = (r * s_inv) % curve.n

    R = u1 * curve.G + u2 * public_key

    return R.x % curve.n == r
```

### 3. Добавление других кривых

```python
def get_curve25519():
    """Кривая Curve25519 (Montgomery)"""
    # Уравнение: By² = x³ + Ax² + x
    # Требует других формул сложения!
    return MontgomeryCurve(...)
```

## Часто задаваемые вопросы

### Q: Почему ECC лучше RSA?

**A:** При том же уровне безопасности:
- 256-битный ключ ECC ≈ 3072-битному RSA
- Меньшие ключи → быстрее операции
- Меньше данных для передачи
- Меньше потребление энергии (важно для IoT)

### Q: Какую кривую выбрать?

**A:** Зависит от задачи:
- **secp256k1**: если нужна совместимость с Bitcoin/Ethereum
- **P-256**: для корпоративных систем, TLS
- **Curve25519**: для максимальной безопасности и производительности

### Q: Можно ли это использовать в продакшене?

**A:** Нет! Используйте:
- `cryptography` (Python)
- `libsodium`
- `OpenSSL`

### Q: Как работает кодирование сообщения в точку?

**A:** Есть несколько методов:
1. **Koblitz encoding**: пробуем x = m·k + j, ищем y
2. **Hash-to-curve**: хешируем m, находим точку
3. **В данной реализации**: используем хеш для простоты

## Полезные ресурсы

### Книги
- "Guide to Elliptic Curve Cryptography" (Hankerson, Menezes, Vanstone)
- "Elliptic Curves: Number Theory and Cryptography" (Lawrence Washington)

### Онлайн-ресурсы
- [SafeCurves](https://safecurves.cr.yp.to/) - анализ безопасности кривых
- [Bitcoin Wiki: secp256k1](https://en.bitcoin.it/wiki/Secp256k1)
- [NIST: Recommended Curves](https://csrc.nist.gov/projects/elliptic-curve-cryptography)

### Интерактивные инструменты
- [Elliptic Curve Calculator](https://www.desmos.com/calculator/ialhd71we3)
- [Point Addition Visualizer](https://andrea.corbellini.name/ecc/interactive/reals-add.html)

## Заключение

Проект **EC-ElGamal** представляет собой полную учебную реализацию шифрования на эллиптических кривых с:

✓ Полной реализацией математики эллиптических кривых  
✓ Двумя стандартными кривыми (secp256k1, P-256)  
✓ Алгоритмом шифрования EC-ElGamal  
✓ Вероятностным шифрованием  
✓ Обширным набором тестов  
✓ Бенчмарками производительности  
✓ Детальной документацией  

Код написан в образовательных целях для понимания принципов работы криптографии на эллиптических кривых.

**Важно**: Для защиты реальных данных используйте проверенные криптографические библиотеки!

---

**Автор**: Учебный проект по криптографии  
**Лицензия**: MIT  
**Версия**: 1.0.0  
**Дата**: Ноябрь 2025
