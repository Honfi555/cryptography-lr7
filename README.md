# Elliptic Curve ElGamal Encryption

Реализация алгоритма Эль-Гамаля на эллиптических кривых (EC-ElGamal) на Python.

## Описание

**EC-ElGamal** — это адаптация классического алгоритма ElGamal для эллиптических кривых. Использование эллиптических кривых позволяет достичь той же безопасности при меньших размерах ключей.

### Преимущества перед классическим ElGamal

| Характеристика | Классический ElGamal | EC-ElGamal |
|----------------|---------------------|------------|
| Размер ключа для 128-бит безопасности | 3072 бит | 256 бит |
| Скорость операций | Медленная | Быстрая |
| Размер подписи/шифротекста | Большой | Компактный |
| Использование | Устаревает | Широко применяется |

### Математические основы

#### Эллиптическая кривая

Кривая в форме Вейерштрасса над простым полем:

```
y² ≡ x³ + ax + b (mod p)
```

Для secp256k1 (Bitcoin):
```
y² ≡ x³ + 7 (mod p)
```

#### Операции

1. **Сложение точек**: P + Q = R
2. **Скалярное умножение**: k·P = P + P + ... + P (k раз)

#### Алгоритм EC-ElGamal

**Генерация ключей:**
1. Выбрать случайное k: 1 < k < n (приватный ключ)
2. Вычислить Q = k·G (публичный ключ), где G - базовая точка

**Шифрование сообщения m:**
1. Преобразовать m в точку M на кривой
2. Выбрать случайное r: 1 < r < n
3. Вычислить C₁ = r·G
4. Вычислить C₂ = M + r·Q
5. Шифротекст: (C₁, C₂)

**Расшифрование:**
1. Вычислить M' = C₂ - k·C₁
2. Декодировать M' обратно в m

### Корректность

```
M' = C₂ - k·C₁
   = (M + r·Q) - k·(r·G)
   = M + r·(k·G) - k·r·G
   = M + r·k·G - k·r·G
   = M
```

## Структура проекта

```
ecc-elgamal/
├── ec_elgamal.py           # Основная реализация
├── static.py               # Конфигурация
├── example.py              # Примеры использования
├── utils.py                # Дополнительные утилиты
├── test_ec_elgamal.py      # Тесты
├── README.md               # Документация
└── pyproject.toml          # Зависимости проекта
```

## Установка

### Требования

- Python 3.8+

### Быстрый старт

```bash
# Проект использует только стандартные библиотеки
python3 ec_elgamal.py
```

## Использование

### Базовый пример

```python
from ec_elgamal import generate_keys, encrypt_with_encoding, decrypt_with_decoding, get_secp256k1

# Выбираем кривую
curve = get_secp256k1()

# Генерируем ключи
keys = generate_keys(curve)

# Шифрование
message = "Hello, ECC!"
ciphertext = encrypt_with_encoding(message, keys.get_public_key(), curve)

# Расшифрование
decrypted = decrypt_with_decoding(ciphertext, keys.get_private_key())

print(f"Исходное: {message}")
print(f"Расшифрованное: {decrypted}")
```

### Выбор кривой

Доступны две стандартные кривые:

```python
from ec_elgamal import get_secp256k1, get_p256

# Bitcoin curve
curve1 = get_secp256k1()

# NIST P-256
curve2 = get_p256()
```

### Операции с точками

```python
from ec_elgamal import get_secp256k1

curve = get_secp256k1()
G = curve.G  # Базовая точка

# Скалярное умножение
P = 7 * G

# Сложение точек
Q = 11 * G
R = P + Q

# Отрицание
neg_P = -P

# Проверка на кривой
assert curve.is_on_curve(P)
```

## Реализованные кривые

### secp256k1

- **Использование**: Bitcoin, Ethereum
- **Уравнение**: y² = x³ + 7
- **Размер**: 256 бит
- **Безопасность**: ~128 бит

```python
p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
```

### P-256 (NIST)

- **Использование**: TLS, SSH
- **Уравнение**: y² = x³ + ax + b
- **Размер**: 256 бит
- **Безопасность**: ~128 бит

## Особенности реализации

### 1. Операции с точками

Реализованы основные операции:
- Сложение точек (метод хорд и касательных)
- Удвоение точки
- Скалярное умножение (метод двойного и сложения)
- Отрицание точки

### 2. Класс Point

```python
class Point:
    def __init__(self, x, y, curve):
        self.x = x
        self.y = y
        self.curve = curve
        self.is_infinity = (x is None and y is None)

    def __add__(self, other):  # Сложение
    def __mul__(self, scalar):  # Скалярное умножение
    def __neg__(self):          # Отрицание
```

### 3. Кодирование сообщений

Проблема: прямое преобразование сообщения в точку на кривой сложно.

**Решение**: Используется хеширование сообщения:
```python
h = SHA-256(message)
x = int(h) mod p
# Находим соответствующую точку (x, y) на кривой
```

### 4. Вероятностное шифрование

Благодаря случайному параметру r, одно и то же сообщение каждый раз шифруется по-разному:

```python
r1 = random.randint(1, n-1)  # Первое шифрование
r2 = random.randint(1, n-1)  # Второе шифрование
# r1 ≠ r2 ⇒ разные шифротексты
```

## Примеры запуска

```bash
# Основная демонстрация
python3 ec_elgamal.py

# Расширенные примеры
python3 example.py

# Запуск тестов
python3 test_ec_elgamal.py

# Бенчмарки
python3 utils.py
```

## Производительность

Бенчмарк на secp256k1 (средние значения):

| Операция | Время |
|----------|-------|
| Скалярное умножение | ~5-10 мс |
| Сложение точек | ~0.1 мс |
| Генерация ключей | ~5-10 мс |
| Шифрование | ~10-15 мс |
| Расшифрование | ~5-10 мс |

## Сравнение с классическим ElGamal

| Параметр | Классический | EC-ElGamal |
|----------|-------------|------------|
| Размер ключа (128-бит безопасность) | 3072 бит | 256 бит |
| Скорость генерации ключей | Медленная | Быстрая |
| Размер шифротекста | 2× сообщения | 2 точки (~512 бит) |
| Сложность реализации | Средняя | Высокая |
| Популярность | Снижается | Растет |

## Применение ECC в реальном мире

### Криптовалюты
- **Bitcoin**: secp256k1 для подписей транзакций
- **Ethereum**: secp256k1 для адресов и подписей

### Протоколы безопасности
- **TLS/SSL**: ECDHE для обмена ключами
- **SSH**: ECDSA для аутентификации

### Мессенджеры
- **Signal**: Curve25519 для E2E шифрования
- **WhatsApp**: Double Ratchet с ECC

## Замечания по безопасности

⚠️ **ВАЖНО**: Данная реализация предназначена для **учебных целей**.

Для продакшена необходимо:

1. **Безопасная генерация случайных чисел**
   ```python
   import secrets
   r = secrets.randbelow(curve.n)  # Вместо random
   ```

2. **Защита от атак по сторонним каналам**
   - Константное время выполнения
   - Защита от timing attacks

3. **Проверенные библиотеки**
   - `cryptography` (Python)
   - `OpenSSL`
   - `libsodium`

4. **Выбор безопасных кривых**
   - Избегать кривых с потенциальными бэкдорами
   - Использовать SafeCurves: Curve25519, secp256k1

## Известные атаки и защита

### 1. Invalid Curve Attack
**Защита**: Всегда проверять, что точка на кривой
```python
assert curve.is_on_curve(point)
```

### 2. Small Subgroup Attack
**Защита**: Проверять порядок точки

### 3. Timing Attacks
**Защита**: Использовать константное время

## Дополнительные ресурсы

### Научные статьи
- Victor S. Miller, "Use of Elliptic Curves in Cryptography" (1985)
- Neal Koblitz, "Elliptic Curve Cryptosystems" (1987)

### Стандарты
- NIST FIPS 186-5: Digital Signature Standard
- SEC 2: Recommended Elliptic Curve Domain Parameters

### Обучающие материалы
- [Wikipedia: Elliptic Curve Cryptography](https://en.wikipedia.org/wiki/Elliptic-curve_cryptography)
- [SafeCurves](https://safecurves.cr.yp.to/)
- [Bitcoin's use of secp256k1](https://en.bitcoin.it/wiki/Secp256k1)

## Расширение функциональности

### Добавление ECDH (Обмен ключами)

```python
def ecdh_shared_secret(private_key_a: int, public_key_b: Point) -> Point:
    """Вычисление общего секрета по протоколу ECDH"""
    return private_key_a * public_key_b
```

### Добавление ECDSA (Цифровая подпись)

```python
def ecdsa_sign(message: bytes, private_key: int, curve: EllipticCurve):
    # Хеширование сообщения
    h = int(hashlib.sha256(message).hexdigest(), 16)

    # Генерация подписи
    k = random.randint(1, curve.n - 1)
    R = k * curve.G
    r = R.x % curve.n
    s = (pow(k, -1, curve.n) * (h + r * private_key)) % curve.n

    return (r, s)
```

## Заключение

Данный проект демонстрирует полную реализацию EC-ElGamal с:

- ✓ Операциями на эллиптических кривых
- ✓ Двумя стандартными кривыми (secp256k1, P-256)
- ✓ Шифрованием и расшифрованием
- ✓ Вероятностным шифрованием
- ✓ Обширными тестами
- ✓ Бенчмарками производительности

**Помните**: используйте только для обучения. Для реальных приложений применяйте проверенные библиотеки!

---

**Автор**: Учебный проект по криптографии  
**Лицензия**: MIT  
**Дата**: Ноябрь 2025
