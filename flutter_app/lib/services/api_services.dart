import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'http://10.0.2.2:5000'; // Replace if needed

  static const List<String> sentimentLabels = ['Negative', 'Neutral', 'Positive'];
  static const List<String> emotionLabels = ['Angry', 'Happy', 'Sad', 'Fearful', 'Surprised']; // Customize based on your model

  static Future<String?> getSentiment(String text) async {
    final url = Uri.parse('\$baseUrl/sentiment/predict');
    final response = await http.post(
      url,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'text': text}),
    );

    if (response.statusCode == 200) {
      final index = jsonDecode(response.body)['sentiment'];
      return sentimentLabels[index];
    } else {
      print('Sentiment error: \${response.body}');
      return null;
    }
  }

  static Future<String?> getEmotion(String text) async {
    final url = Uri.parse('\$baseUrl/emotion/predict');
    final response = await http.post(
      url,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'text': text}),
    );

    if (response.statusCode == 200) {
      final index = int.parse(jsonDecode(response.body)['emotion']);
      return emotionLabels[index];
    } else {
      print('Emotion error: \${response.body}');
      return null;
    }
  }
}