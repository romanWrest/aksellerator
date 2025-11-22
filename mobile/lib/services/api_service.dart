import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/sensor_data.dart';
import '../models/prediction.dart';
import '../models/alert.dart';

class ApiService {
  static const String baseUrl = 'http://localhost:8000'; // Для эмулятора: http://10.0.2.2:8000

  String? _token;

  Future<void> _loadToken() async {
    if (_token == null) {
      final prefs = await SharedPreferences.getInstance();
      _token = prefs.getString('auth_token');
    }
  }

  Map<String, String> _getHeaders() {
    return {
      'Content-Type': 'application/json',
      if (_token != null) 'Authorization': 'Bearer $_token',
    };
  }

  Future<String?> login(String email, String password) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/auth/login'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'email': email, 'password': password}),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _token = data['access_token'];

        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('auth_token', _token!);

        return _token;
      }
      return null;
    } catch (e) {
      print('Ошибка входа: $e');
      return null;
    }
  }

  Future<bool> register(String email, String password, String fullName) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/auth/register'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'email': email,
          'password': password,
          'full_name': fullName,
        }),
      );

      return response.statusCode == 201;
    } catch (e) {
      print('Ошибка регистрации: $e');
      return false;
    }
  }

  Future<List<SensorData>> getSensorData({int hours = 24}) async {
    await _loadToken();
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/sensor-data?hours=$hours'),
        headers: _getHeaders(),
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        return data.map((json) => SensorData.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      print('Ошибка получения данных сенсоров: $e');
      return [];
    }
  }

  Future<SensorData?> getLatestSensorData() async {
    await _loadToken();
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/sensor-data/latest'),
        headers: _getHeaders(),
      );

      if (response.statusCode == 200) {
        return SensorData.fromJson(jsonDecode(response.body));
      }
      return null;
    } catch (e) {
      print('Ошибка получения последних данных: $e');
      return null;
    }
  }

  Future<List<Prediction>> getPredictions({int hours = 24}) async {
    await _loadToken();
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/predictions?hours=$hours'),
        headers: _getHeaders(),
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        return data.map((json) => Prediction.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      print('Ошибка получения прогнозов: $e');
      return [];
    }
  }

  Future<List<Alert>> getAlerts({int hours = 24, bool unreadOnly = false}) async {
    await _loadToken();
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/alerts?hours=$hours&unread_only=$unreadOnly'),
        headers: _getHeaders(),
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        return data.map((json) => Alert.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      print('Ошибка получения алертов: $e');
      return [];
    }
  }

  Future<bool> markAlertAsRead(String alertId) async {
    await _loadToken();
    try {
      final response = await http.patch(
        Uri.parse('$baseUrl/alerts/$alertId/read'),
        headers: _getHeaders(),
      );

      return response.statusCode == 200;
    } catch (e) {
      print('Ошибка пометки алерта: $e');
      return false;
    }
  }

  Future<void> logout() async {
    _token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('auth_token');
  }
}
