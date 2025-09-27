import 'package:flutter/material.dart';
import 'flutter_app/lib/screens/text_input_screen.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Mood Journal AI',
      theme: ThemeData(primarySwatch: Colors.teal),
      home: TextInputScreen(),
    );
  }
}