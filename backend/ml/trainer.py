import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import joblib
from datetime import datetime, timedelta
import os


def generate_synthetic_data(num_samples=10000, output_file="../data/synthetic_data.csv"):
    """Генерация синтетических данных для обучения"""
    np.random.seed(42)

    data = []
    start_time = datetime.utcnow() - timedelta(days=60)

    # Нормальные диапазоны
    normal_temp = (20, 28)
    normal_ph = (6.5, 8.5)
    normal_do = (5, 9)
    normal_ammonia = (0, 0.5)

    for i in range(num_samples):
        timestamp = start_time + timedelta(minutes=i * 5)

        # 90% нормальных данных, 10% с аномалиями
        is_anomaly = np.random.random() < 0.1

        if is_anomaly:
            # Создаём аномалию в одном из параметров
            anomaly_type = np.random.choice(['temperature', 'ph', 'dissolved_oxygen', 'ammonia'])

            if anomaly_type == 'temperature':
                temp = np.random.choice([
                    np.random.uniform(15, 19),  # Слишком холодно
                    np.random.uniform(30, 35)   # Слишком жарко
                ])
            else:
                temp = np.random.normal((normal_temp[0] + normal_temp[1]) / 2, 1.5)

            if anomaly_type == 'ph':
                ph = np.random.choice([
                    np.random.uniform(5, 6.3),   # Слишком кислая
                    np.random.uniform(8.7, 10)   # Слишком щелочная
                ])
            else:
                ph = np.random.normal((normal_ph[0] + normal_ph[1]) / 2, 0.3)

            if anomaly_type == 'dissolved_oxygen':
                do = np.random.uniform(0, 4)  # Низкий кислород
            else:
                do = np.random.normal((normal_do[0] + normal_do[1]) / 2, 0.8)

            if anomaly_type == 'ammonia':
                ammonia = np.random.uniform(1, 5)  # Высокий аммиак
            else:
                ammonia = np.random.uniform(normal_ammonia[0], normal_ammonia[1])

            label = 1
        else:
            # Нормальные данные с небольшими колебаниями
            temp = np.random.normal((normal_temp[0] + normal_temp[1]) / 2, 1.5)
            ph = np.random.normal((normal_ph[0] + normal_ph[1]) / 2, 0.3)
            do = np.random.normal((normal_do[0] + normal_do[1]) / 2, 0.8)
            ammonia = np.random.uniform(normal_ammonia[0], normal_ammonia[1])
            label = 0

        # Ограничиваем значения в разумных пределах
        temp = np.clip(temp, 10, 40)
        ph = np.clip(ph, 4, 11)
        do = np.clip(do, 0, 15)
        ammonia = np.clip(ammonia, 0, 10)

        data.append({
            'timestamp': timestamp,
            'temperature': round(temp, 2),
            'ph': round(ph, 2),
            'dissolved_oxygen': round(do, 2),
            'ammonia': round(ammonia, 3),
            'is_anomaly': label
        })

    df = pd.DataFrame(data)

    # Создаём директорию если не существует
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"Сгенерировано {num_samples} записей в {output_file}")
    print(f"Аномалий: {df['is_anomaly'].sum()} ({df['is_anomaly'].sum() / len(df) * 100:.1f}%)")

    return df


def create_sequences(data, seq_length=12):
    """Создание последовательностей для LSTM (12 записей = 1 час при 5 мин интервалах)"""
    X, y = [], []

    for i in range(len(data) - seq_length):
        X.append(data[i:i + seq_length])
        y.append(data[i + seq_length])

    return np.array(X), np.array(y)


def train_model(data_file="../data/synthetic_data.csv", model_output="ml/model_lstm.h5", scaler_output="ml/scaler.pkl"):
    """Обучение LSTM модели"""
    print("Загрузка данных...")
    df = pd.read_csv(data_file)

    # Подготовка данных
    features = ['temperature', 'ph', 'dissolved_oxygen', 'ammonia']
    X_data = df[features].values
    y_data = df['is_anomaly'].values

    # Нормализация
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X_data)

    # Создание последовательностей
    seq_length = 12  # 1 час данных (12 * 5 минут)
    X_seq, y_seq = create_sequences(X_scaled, seq_length)

    # Разделение на train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X_seq, y_seq, test_size=0.2, random_state=42, stratify=y_seq
    )

    print(f"Train samples: {len(X_train)}, Test samples: {len(X_test)}")

    # Создание модели LSTM
    model = Sequential([
        LSTM(64, input_shape=(seq_length, len(features)), return_sequences=True),
        Dropout(0.2),
        LSTM(32, return_sequences=False),
        Dropout(0.2),
        Dense(16, activation='relu'),
        Dense(1, activation='sigmoid')
    ])

    model.compile(
        optimizer='adam',
        loss='binary_crossentropy',
        metrics=['accuracy', tf.keras.metrics.Precision(), tf.keras.metrics.Recall()]
    )

    print("Обучение модели...")
    history = model.fit(
        X_train, y_train,
        epochs=20,
        batch_size=32,
        validation_split=0.2,
        verbose=1
    )

    # Оценка модели
    print("\nОценка на тестовой выборке:")
    test_loss, test_acc, test_precision, test_recall = model.evaluate(X_test, y_test, verbose=0)
    print(f"Accuracy: {test_acc * 100:.2f}%")
    print(f"Precision: {test_precision * 100:.2f}%")
    print(f"Recall: {test_recall * 100:.2f}%")

    # Сохранение модели и scaler
    os.makedirs(os.path.dirname(model_output), exist_ok=True)
    model.save(model_output)
    joblib.dump(scaler, scaler_output)

    print(f"\nМодель сохранена: {model_output}")
    print(f"Scaler сохранен: {scaler_output}")

    return model, scaler, test_acc


if __name__ == "__main__":
    # Генерация данных
    print("=" * 50)
    print("Генерация синтетических данных")
    print("=" * 50)
    generate_synthetic_data(num_samples=10000)

    # Обучение модели
    print("\n" + "=" * 50)
    print("Обучение модели")
    print("=" * 50)
    train_model()
