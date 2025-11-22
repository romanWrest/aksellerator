class Alert {
  final String id;
  final String userId;
  final DateTime timestamp;
  final String alertType;
  final String severity;
  final String message;
  final Map<String, dynamic> details;
  final bool isRead;

  Alert({
    required this.id,
    required this.userId,
    required this.timestamp,
    required this.alertType,
    required this.severity,
    required this.message,
    required this.details,
    required this.isRead,
  });

  factory Alert.fromJson(Map<String, dynamic> json) {
    return Alert(
      id: json['id'] as String,
      userId: json['user_id'] as String,
      timestamp: DateTime.parse(json['timestamp'] as String),
      alertType: json['alert_type'] as String,
      severity: json['severity'] as String,
      message: json['message'] as String,
      details: json['details'] as Map<String, dynamic>,
      isRead: json['is_read'] as bool,
    );
  }
}
