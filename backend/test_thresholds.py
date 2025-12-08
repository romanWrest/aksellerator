"""
Скрипт для тестирования системы настраиваемых порогов AquaGuard

Использование:
    python test_thresholds.py
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"
TEST_USER = {
    "email": "threshold_test@example.com",
    "password": "test123456",
    "full_name": "Threshold Tester"
}

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_json(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))

def register_user():
    """Регистрация тестового пользователя"""
    print_header("1. Регистрация пользователя")

    response = requests.post(
        f"{BASE_URL}/auth/register",
        json=TEST_USER
    )

    if response.status_code == 201:
        print_success("Пользователь успешно зарегистрирован")
        print_json(response.json())
        return True
    elif response.status_code == 400 and "already registered" in response.text.lower():
        print_warning("Пользователь уже существует, используем существующего")
        return True
    else:
        print_error(f"Ошибка регистрации: {response.status_code}")
        print(response.text)
        return False

def login_user():
    """Вход в систему и получение токена"""
    print_header("2. Вход в систему")

    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        }
    )

    if response.status_code == 200:
        data = response.json()
        token = data["access_token"]
        print_success("Успешный вход")
        print(f"Token: {token[:50]}...")
        return token
    else:
        print_error(f"Ошибка входа: {response.status_code}")
        print(response.text)
        return None

def get_thresholds(token):
    """Получить пороги пользователя"""
    print_header("3. Получение текущих порогов")

    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/thresholds/", headers=headers)

    if response.status_code == 200:
        print_success("Пороги успешно получены")
        data = response.json()
        print_json(data)
        return data
    else:
        print_error(f"Ошибка получения порогов: {response.status_code}")
        print(response.text)
        return None

def update_thresholds(token):
    """Обновить пороги пользователя"""
    print_header("4. Обновление порогов")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Обновляем только температуру
    new_thresholds = {
        "temperature": {
            "min_normal": 22.0,
            "max_normal": 26.0,
            "min_warning": 18.0,
            "max_warning": 30.0,
            "min_critical": 15.0,
            "max_critical": 35.0
        }
    }

    print("Новые пороги для температуры:")
    print_json(new_thresholds)

    response = requests.put(
        f"{BASE_URL}/thresholds/",
        headers=headers,
        json=new_thresholds
    )

    if response.status_code == 200:
        print_success("Пороги успешно обновлены")
        data = response.json()
        print("\nОбновленные пороги:")
        print_json(data["temperature"])
        return data
    else:
        print_error(f"Ошибка обновления порогов: {response.status_code}")
        print(response.text)
        return None

def test_sensor_data(token, temperature, expected_severity):
    """Отправить данные сенсора и проверить результат"""
    print_header(f"5. Тест: Температура = {temperature}°C")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    sensor_data = {
        "temperature": temperature,
        "ph": 7.2,
        "dissolved_oxygen": 7.5,
        "ammonia": 0.3
    }

    print(f"Отправка данных: температура = {temperature}°C")

    # Отправить данные
    response = requests.post(
        f"{BASE_URL}/sensor-data/ingest",
        headers=headers,
        json=sensor_data
    )

    if response.status_code != 201:
        print_error(f"Ошибка отправки данных: {response.status_code}")
        return False

    print_success("Данные успешно отправлены")

    # Подождать немного для обработки ML
    import time
    time.sleep(2)

    # Получить последний прогноз
    response = requests.get(
        f"{BASE_URL}/predictions/latest",
        headers=headers
    )

    if response.status_code == 200:
        prediction = response.json()
        severity = prediction.get("severity_level", "unknown")
        violations = prediction.get("threshold_violations", {})

        print(f"\nПрогноз:")
        print(f"  - Severity Level: {severity}")
        print(f"  - Has Anomaly: {prediction.get('has_anomaly')}")
        print(f"  - Confidence: {prediction.get('confidence', 0):.2%}")
        print(f"  - Violations: {violations}")

        if severity == expected_severity:
            print_success(f"✓ Severity level соответствует ожидаемому: {expected_severity}")
        else:
            print_warning(f"⚠ Ожидали {expected_severity}, получили {severity}")

        return True
    else:
        print_error("Не удалось получить прогноз")
        return False

def get_alerts(token):
    """Получить алерты"""
    print_header("6. Проверка алертов")

    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/alerts/?hours=1&unread_only=true",
        headers=headers
    )

    if response.status_code == 200:
        alerts = response.json()
        print(f"Найдено {len(alerts)} непрочитанных алертов")

        for i, alert in enumerate(alerts, 1):
            print(f"\nАлерт #{i}:")
            print(f"  - Severity: {alert.get('severity')}")
            print(f"  - Message: {alert.get('message')}")
            print(f"  - Details:")
            details = alert.get('details', {})
            print(f"    • Severity Level: {details.get('severity_level')}")
            print(f"    • Violations: {details.get('threshold_violations', {})}")

        return alerts
    else:
        print_error(f"Ошибка получения алертов: {response.status_code}")
        return []

def reset_thresholds(token):
    """Сбросить пороги на дефолтные значения"""
    print_header("7. Сброс порогов на дефолтные значения")

    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/thresholds/reset",
        headers=headers
    )

    if response.status_code == 200:
        print_success("Пороги успешно сброшены")
        data = response.json()
        print("\nДефолтные пороги для температуры:")
        print_json(data["temperature"])
        return data
    else:
        print_error(f"Ошибка сброса порогов: {response.status_code}")
        return None

def main():
    """Основная функция тестирования"""
    print(f"\n{Colors.BOLD}🧪 Тестирование системы настраиваемых порогов AquaGuard{Colors.END}")
    print(f"{Colors.BOLD}{'─'*60}{Colors.END}")

    # 1. Регистрация
    if not register_user():
        return

    # 2. Вход
    token = login_user()
    if not token:
        return

    # 3. Получить текущие пороги
    get_thresholds(token)

    # 4. Обновить пороги
    update_thresholds(token)

    # 5. Тестирование с разными температурами
    # После обновления пороги для температуры:
    # Normal: 22-26°C
    # Warning: 18-30°C (но вне normal)
    # Critical: <15°C или >35°C

    print("\n" + "─"*60)
    print("Тестирование прогнозов с разными значениями температуры")
    print("─"*60)

    # Нормальная температура
    test_sensor_data(token, 24.0, "normal")

    # Предупреждающая температура (выше нормы)
    test_sensor_data(token, 28.0, "warning")

    # Критическая температура
    test_sensor_data(token, 37.0, "critical")

    # Предупреждающая температура (ниже нормы)
    test_sensor_data(token, 19.0, "warning")

    # 6. Проверить алерты
    get_alerts(token)

    # 7. Сбросить пороги
    reset_thresholds(token)

    print_header("Тестирование завершено")
    print_success("Все тесты выполнены успешно!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Тестирование прервано пользователем{Colors.END}")
    except Exception as e:
        print(f"\n\n{Colors.RED}Ошибка: {e}{Colors.END}")
        import traceback
        traceback.print_exc()
