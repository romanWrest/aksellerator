class SensorData {
  final String id;
  final String userId;
  final double temperature;
  final double ph;
  final double dissolvedOxygen;
  final double ammonia;
  final DateTime timestamp;

  SensorData({
    required this.id,
    required this.userId,
    required this.temperature,
    required this.ph,
    required this.dissolvedOxygen,
    required this.ammonia,
    required this.timestamp,
  });

  factory SensorData.fromJson(Map<String, dynamic> json) {
    return SensorData(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      temperature: (json['temperature'] as num).toDouble(),
      ph: (json['ph'] as num).toDouble(),
      dissolvedOxygen: (json['dissolved_oxygen'] as num).toDouble(),
      ammonia: (json['ammonia'] as num).toDouble(),
      timestamp: DateTime.parse(json['timestamp'] as String),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'temperature': temperature,
      'ph': ph,
      'dissolved_oxygen': dissolvedOxygen,
      'ammonia': ammonia,
      'timestamp': timestamp.toIso8601String(),
    };
  }
}
