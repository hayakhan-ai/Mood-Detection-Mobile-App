import 'package:flutter/material.dart';
import 'flutter_app/lib/services/api_services.dart';
import 'mood_result_screen.dart';

class TextInputScreen extends StatefulWidget {
  @override
  _TextInputScreenState createState() => _TextInputScreenState();
}

class _TextInputScreenState extends State<TextInputScreen> {
  final TextEditingController _controller = TextEditingController();
  bool _loading = false;

  void _analyzeMood() async {
    setState(() {
      _loading = true;
    });

    final text = _controller.text;
    final sentiment = await ApiService.getSentiment(text);
    final emotion = await ApiService.getEmotion(text);

    if (sentiment != null && emotion != null) {
        Navigator.push(
        context,
        MaterialPageRoute(
          builder: (context) => MoodResultScreen(
             sentiment: sentiment,
             emotion: emotion,
            ),
          ),
     );
    }
   else {
        ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error analyzing mood.')),
        );
      }
    }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Mood Journal')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            TextField(
              controller: _controller,
              decoration: InputDecoration(
                labelText: 'Enter your thoughts',
                border: OutlineInputBorder(),
              ),
              maxLines: 4,
            ),
            SizedBox(height: 20),
            ElevatedButton(
              onPressed: _loading ? null : _analyzeMood,
              child: _loading ? CircularProgressIndicator() : Text('Analyze Mood'),
            ),
          ],
        ),
      ),
    );
  }
}
