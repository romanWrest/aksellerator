"""
Скрипт инициализации ML модели
Запускается автоматически при первом запуске если модель не найдена
"""
import os
import sys

def check_and_train_model():
    """Проверка наличия модели и обучение если необходимо"""
    model_path = "ml/model_rf.pkl"
    scaler_path = "ml/scaler.pkl"

    if os.path.exists(model_path) and os.path.exists(scaler_path):
        print("✅ ML модель уже обучена и готова к использованию")
        return True

    print("⚠️  ML модель не найдена. Начинаю обучение...")
    print("="*60)

    try:
        # Импортируем trainer
        sys.path.append(os.path.dirname(__file__))
        from ml.trainer_simple import generate_synthetic_data, train_model

        # Генерируем данные
        print("\n1. Генерация синтетических данных...")
        df, data_file = generate_synthetic_data(num_samples=10000)

        # Обучаем модель
        print("\n2. Обучение модели...")
        model, scaler, accuracy = train_model(data_file)

        print("\n" + "="*60)
        print(f"✅ Модель успешно обучена! Точность: {accuracy*100:.2f}%")
        print("="*60)

        return True

    except Exception as e:
        print(f"\n❌ Ошибка при обучении модели: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = check_and_train_model()
    sys.exit(0 if success else 1)
