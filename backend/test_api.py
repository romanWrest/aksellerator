"""
Тестовый скрипт для проверки работы API
"""
import requests
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Проверка health endpoint"""
    print("Проверка health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_register_login():
    """Тест регистрации и входа"""
    print("Регистрация нового пользователя...")

    # Регистрация
    register_data = {
        "email": f"test_{int(time.time())}@example.com",
        "password": "password123",
        "full_name": "Тестовый Пользователь"
    }

    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    print(f"Регистрация: {response.status_code}")

    if response.status_code != 201:
        print("Ошибка регистрации:", response.text)
        return None

    # Вход
    print("\nВход в систему...")
    login_data = {
        "email": register_data["email"],
        "password": register_data["password"]
    }

    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"Вход: {response.status_code}")

    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"Получен токен: {token[:50]}...")
        return token
    else:
        print("Ошибка входа:", response.text)
        return None

def test_sensor_data(token):
    """Тест отправки данных сенсоров"""
    print("\n" + "="*50)
    print("Тестирование отправки данных сенсоров")
    print("="*50)

    headers = {"Authorization": f"Bearer {token}"}

    # Нормальные данные
    print("\n1. Отправка нормальных данных...")
    normal_data = {
        "temperature": 24.5,
        "ph": 7.2,
        "dissolved_oxygen": 7.5,
        "ammonia": 0.3
    }

    response = requests.post(
        f"{BASE_URL}/sensor-data/ingest",
        json=normal_data,
        headers=headers
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 201:
        print("Данные успешно отправлены")
    else:
        print("Ошибка:", response.text)

    time.sleep(2)

    # Аномальные данные
    print("\n2. Отправка аномальных данных (высокая температура)...")
    anomaly_data = {
        "temperature": 35.0,  # Аномалия!
        "ph": 7.2,
        "dissolved_oxygen": 7.5,
        "ammonia": 0.3
    }

    response = requests.post(
        f"{BASE_URL}/sensor-data/ingest",
        json=anomaly_data,
        headers=headers
    )
    print(f"Status: {response.status_code}")

    time.sleep(2)

    # Получение данных
    print("\n3. Получение последних данных...")
    response = requests.get(f"{BASE_URL}/sensor-data/latest", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Температура: {data['temperature']}°C")
        print(f"pH: {data['ph']}")
        print(f"Кислород: {data['dissolved_oxygen']} мг/л")
        print(f"Аммиак: {data['ammonia']} мг/л")

def test_predictions(token):
    """Тест получения прогнозов"""
    print("\n" + "="*50)
    print("Тестирование прогнозов")
    print("="*50)

    headers = {"Authorization": f"Bearer {token}"}

    time.sleep(3)  # Даем время на создание прогноза

    print("\nПолучение последнего прогноза...")
    response = requests.get(f"{BASE_URL}/predictions/latest", headers=headers)

    if response.status_code == 200:
        prediction = response.json()
        print(f"Аномалия обнаружена: {prediction['has_anomaly']}")
        if prediction['has_anomaly']:
            print(f"Тип: {prediction['anomaly_type']}")
            print(f"Уверенность: {prediction['confidence']*100:.1f}%")
    elif response.status_code == 404:
        print("Прогнозы пока не созданы. Отправьте больше данных.")
    else:
        print("Ошибка:", response.text)

    # Аномалии
    print("\nПолучение всех аномалий...")
    response = requests.get(f"{BASE_URL}/predictions/anomalies", headers=headers)

    if response.status_code == 200:
        anomalies = response.json()
        print(f"Найдено аномалий: {len(anomalies)}")
        for anomaly in anomalies[:3]:
            print(f"- {anomaly['anomaly_type']}: {anomaly['confidence']*100:.1f}%")

def test_alerts(token):
    """Тест получения алертов"""
    print("\n" + "="*50)
    print("Тестирование алертов")
    print("="*50)

    headers = {"Authorization": f"Bearer {token}"}

    print("\nПолучение непрочитанных алертов...")
    response = requests.get(
        f"{BASE_URL}/alerts?unread_only=true",
        headers=headers
    )

    if response.status_code == 200:
        alerts = response.json()
        print(f"Найдено алертов: {len(alerts)}")
        for alert in alerts[:3]:
            print(f"- [{alert['severity'].upper()}] {alert['message']}")
    else:
        print("Ошибка:", response.text)

def main():
    """Главная функция"""
    print("="*50)
    print("ТЕСТИРОВАНИЕ AquaGuard API")
    print("="*50)
    print()

    # 1. Health check
    test_health()

    # 2. Регистрация и вход
    token = test_register_login()

    if not token:
        print("Не удалось получить токен. Тестирование прервано.")
        return

    # 3. Тестирование данных сенсоров
    test_sensor_data(token)

    # 4. Тестирование прогнозов
    test_predictions(token)

    # 5. Тестирование алертов
    test_alerts(token)

    print("\n" + "="*50)
    print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("="*50)

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\nОшибка: Не удалось подключиться к серверу.")
        print("Убедитесь, что backend запущен на http://localhost:8000")
    except Exception as e:
        print(f"\nОшибка: {e}")
