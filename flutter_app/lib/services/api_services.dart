import 'dart:convert';

import 'package:http/http.dart' as http;

class EmotionPrediction {
  const EmotionPrediction({required this.emotion, required this.score, required this.alternatives});

  final String emotion;
  final double score;
  final List<EmotionScore> alternatives;

  factory EmotionPrediction.fromJson(Map<String, dynamic> json) {
    final alternatives = (json['alternatives'] as List<dynamic>? ?? const [])
        .whereType<Map<String, dynamic>>()
        .map(EmotionScore.fromJson)
        .toList(growable: false);
    return EmotionPrediction(
      emotion: json['emotion'] as String,
      score: (json['score'] as num).toDouble(),
      alternatives: alternatives,
    );
  }
}

class EmotionScore {
  const EmotionScore({required this.emotion, required this.score});

  final String emotion;
  final double score;

  factory EmotionScore.fromJson(Map<String, dynamic> json) => EmotionScore(
        emotion: json['emotion'] as String,
        score: (json['score'] as num).toDouble(),
      );
}

class ApiService {
  // Android emulator loopback to the development machine.
  static const String baseUrl = 'http://10.0.2.2:5000';

  static Future<EmotionPrediction> getEmotion(String imagePath) async {
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/emotion/predict'),
    )..files.add(await http.MultipartFile.fromPath('image', imagePath));

    final streamedResponse = await request.send().timeout(const Duration(seconds: 60));
    final response = await http.Response.fromStream(streamedResponse);
    final body = jsonDecode(response.body) as Map<String, dynamic>;
    if (response.statusCode != 200) {
      throw Exception(body['error'] ?? 'Emotion request failed.');
    }
    return EmotionPrediction.fromJson(body);
  }
}
