import 'package:flutter/material.dart';
import 'package:mood_journal_ai/screens/home_screen.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'MoodLens',
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF315B52),
          brightness: Brightness.light,
          surface: const Color(0xFFFAF7F1),
        ),
        scaffoldBackgroundColor: const Color(0xFFFAF7F1),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFFFAF7F1),
          foregroundColor: Color(0xFF1E302C),
          elevation: 0,
          centerTitle: false,
        ),
        textTheme: ThemeData.light().textTheme.apply(
          bodyColor: const Color(0xFF1E302C),
          displayColor: const Color(0xFF1E302C),
        ),
        snackBarTheme: SnackBarThemeData(
          behavior: SnackBarBehavior.floating,
          backgroundColor: const Color(0xFF263B36),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        ),
      ),
      home: const HomeScreen(),
    );
  }
}
