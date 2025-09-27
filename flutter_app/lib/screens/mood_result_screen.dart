import 'package:flutter/material.dart';

class MoodResultScreen extends StatelessWidget {
  final String sentiment;
  final String emotion;

  MoodResultScreen({required this.sentiment, required this.emotion});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Mood Result')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Predicted Sentiment: \$sentiment',
                  style: TextStyle(fontSize: 24)),
              SizedBox(height: 20),
              Text('Predicted Emotion: \$emotion',
                  style: TextStyle(fontSize: 24)),
            ],
          ),
        ),
      ),
    );
  }
}
