import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report
import joblib
from datetime import datetime, timedelta
import os
import sys

# Добавляем путь для импорта
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def generate_synthetic_data(num_samples=10000, output_file="data/synthetic_data.csv"):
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
    output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', output_file)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Сгенерировано {num_samples} записей в {output_path}")
    print(f"Аномалий: {df['is_anomaly'].sum()} ({df['is_anomaly'].sum() / len(df) * 100:.1f}%)")

    return df, output_path


def train_model(data_file, model_output="ml/model_rf.pkl", scaler_output="ml/scaler.pkl"):
    """Обучение Random Forest модели"""
    print("\nЗагрузка данных...")
    df = pd.read_csv(data_file)

    # Подготовка данных
    features = ['temperature', 'ph', 'dissolved_oxygen', 'ammonia']
    X = df[features].values
    y = df['is_anomaly'].values

    # Разделение на train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Train samples: {len(X_train)}, Test samples: {len(X_test)}")
    print(f"Train anomalies: {y_train.sum()}, Test anomalies: {y_test.sum()}")

    # Нормализация
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Создание и обучение модели Random Forest
    print("\nОбучение модели Random Forest...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1,
        class_weight='balanced'
    )

    model.fit(X_train_scaled, y_train)

    # Оценка модели
    print("\nОценка на тестовой выборке:")
    y_pred = model.predict(X_test_scaled)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)

    print(f"Accuracy:  {accuracy * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall:    {recall * 100:.2f}%")

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Anomaly']))

    # Важность признаков
    print("\nВажность признаков:")
    for feat, importance in zip(features, model.feature_importances_):
        print(f"  {feat}: {importance:.4f}")

    # Сохранение модели и scaler
    model_path = os.path.join(os.path.dirname(__file__), os.path.basename(model_output))
    scaler_path = os.path.join(os.path.dirname(__file__), os.path.basename(scaler_output))

    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)

    print(f"\nМодель сохранена: {model_path}")
    print(f"Scaler сохранен: {scaler_path}")

    return model, scaler, accuracy


if __name__ == "__main__":
    # Генерация данных
    print("=" * 60)
    print("ГЕНЕРАЦИЯ СИНТЕТИЧЕСКИХ ДАННЫХ")
    print("=" * 60)
    df, data_file = generate_synthetic_data(num_samples=10000)

    # Обучение модели
    print("\n" + "=" * 60)
    print("ОБУЧЕНИЕ МОДЕЛИ")
    print("=" * 60)
    model, scaler, acc = train_model(data_file)

    print("\n" + "=" * 60)
    print(f"ГОТОВО! Точность модели: {acc * 100:.2f}%")
    print("=" * 60)
