import 'package:flutter/material.dart';
import 'camera_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(24, 18, 24, 28),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: const Color(0xFF315B52),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: const Icon(Icons.mood_rounded, color: Color(0xFFFFE7A6), size: 30),
                  ),
                  const SizedBox(width: 12),
                  const Text(
                    'MoodLens',
                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, letterSpacing: -.4),
                  ),
                ],
              ),
              const SizedBox(height: 44),
              const Text(
                'A moment to\ncheck in.',
                style: TextStyle(fontSize: 42, height: 1.08, fontWeight: FontWeight.w800, letterSpacing: -1.5),
              ),
              const SizedBox(height: 14),
              Text(
                'Use a face photo to get an AI estimate of the expression you’re showing.',
                style: TextStyle(fontSize: 16, height: 1.5, color: const Color(0xFF1E302C).withValues(alpha: .68)),
              ),
              const SizedBox(height: 30),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  color: const Color(0xFFE4EEE5),
                  borderRadius: BorderRadius.circular(28),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      width: 62,
                      height: 62,
                      decoration: BoxDecoration(color: Colors.white.withValues(alpha: .78), shape: BoxShape.circle),
                      child: const Icon(Icons.face_retouching_natural_rounded, size: 34, color: Color(0xFF315B52)),
                    ),
                    const SizedBox(height: 22),
                    const Text('Face emotion', style: TextStyle(fontSize: 23, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 8),
                    Text(
                      'Take a photo now or choose one from your gallery.',
                      style: TextStyle(fontSize: 15, height: 1.45, color: const Color(0xFF1E302C).withValues(alpha: .68)),
                    ),
                    const SizedBox(height: 22),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const CameraScreen())),
                        icon: const Icon(Icons.arrow_forward_rounded),
                        label: const Text('Check my expression'),
                        style: FilledButton.styleFrom(
                          backgroundColor: const Color(0xFF315B52),
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 17),
                          textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(Icons.info_outline_rounded, size: 19, color: Color(0xFF688078)),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      'This is an automated estimate of facial expression, not a diagnosis or a measure of how you truly feel.',
                      style: TextStyle(fontSize: 13, height: 1.45, color: const Color(0xFF1E302C).withValues(alpha: .64)),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
