class Prediction {
  final String id;
  final String userId;
  final DateTime timestamp;
  final DateTime predictionFor;
  final bool hasAnomaly;
  final String? anomalyType;
  final Map<String, double> predictedValues;
  final double confidence;

  Prediction({
    required this.id,
    required this.userId,
    required this.timestamp,
    required this.predictionFor,
    required this.hasAnomaly,
    this.anomalyType,
    required this.predictedValues,
    required this.confidence,
  });

  factory Prediction.fromJson(Map<String, dynamic> json) {
    return Prediction(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      timestamp: DateTime.parse(json['timestamp'] as String),
      predictionFor: DateTime.parse(json['prediction_for'] as String),
      hasAnomaly: json['has_anomaly'] as bool,
      anomalyType: json['anomaly_type'] as String?,
      predictedValues: Map<String, double>.from(
        (json['predicted_values'] as Map).map(
          (key, value) => MapEntry(key as String, (value as num).toDouble()),
        ),
      ),
      confidence: (json['confidence'] as num).toDouble(),
    );
  }
}
