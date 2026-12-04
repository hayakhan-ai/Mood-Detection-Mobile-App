import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../services/api_services.dart';

class CameraScreen extends StatefulWidget {
  const CameraScreen({super.key});

  @override
  State<CameraScreen> createState() => _CameraScreenState();
}

class _CameraScreenState extends State<CameraScreen> {
  final ImagePicker _picker = ImagePicker();
  XFile? _image;
  EmotionPrediction? _prediction;
  bool _loading = false;

  Future<void> _selectImage(ImageSource source) async {
    try {
      final image = await _picker.pickImage(source: source, imageQuality: 92);
      if (image == null || !mounted) return;
      setState(() {
        _image = image;
        _prediction = null;
        _loading = true;
      });
      final result = await ApiService.getEmotion(image.path);
      if (mounted) setState(() => _prediction = result);
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Could not analyze the photo: $error')),
        );
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Face emotion')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 8, 20, 28),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Let’s check in.',
                style: TextStyle(fontSize: 30, fontWeight: FontWeight.w800, letterSpacing: -.7),
              ),
              const SizedBox(height: 8),
              Text(
                'Choose a clear photo with one face, looking toward the camera.',
                style: TextStyle(fontSize: 15, height: 1.45, color: const Color(0xFF1E302C).withValues(alpha: .68)),
              ),
              const SizedBox(height: 22),
              AspectRatio(
                aspectRatio: 1.08,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(26),
                  child: Container(
                    color: const Color(0xFFE8E7DF),
                    child: _image == null
                        ? const Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.face_retouching_natural_rounded, size: 74, color: Color(0xFF78918A)),
                              SizedBox(height: 12),
                              Text('Your photo will appear here', style: TextStyle(color: Color(0xFF526B64))),
                            ],
                          )
                        : Stack(
                            fit: StackFit.expand,
                            children: [
                              Image.file(File(_image!.path), fit: BoxFit.contain),
                              if (_loading)
                                ColoredBox(
                                  color: Colors.black.withValues(alpha: .34),
                                  child: const Center(
                                    child: CircularProgressIndicator(color: Colors.white),
                                  ),
                                ),
                            ],
                          ),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: FilledButton.icon(
                      onPressed: _loading ? null : () => _selectImage(ImageSource.camera),
                      icon: const Icon(Icons.camera_alt_rounded),
                      label: const Text('Take photo'),
                      style: FilledButton.styleFrom(
                        backgroundColor: const Color(0xFF315B52),
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 15),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _loading ? null : () => _selectImage(ImageSource.gallery),
                      icon: const Icon(Icons.photo_library_outlined),
                      label: const Text('Choose photo'),
                      style: OutlinedButton.styleFrom(
                        foregroundColor: const Color(0xFF315B52),
                        padding: const EdgeInsets.symmetric(vertical: 15),
                        side: const BorderSide(color: Color(0xFF9BAEA7)),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                      ),
                    ),
                  ),
                ],
              ),
              if (_prediction != null) ...[
                const SizedBox(height: 20),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: const Color(0xFFE4EEE5),
                    borderRadius: BorderRadius.circular(22),
                  ),
                  child: Row(
                    children: [
                      const CircleAvatar(
                        radius: 25,
                        backgroundColor: Colors.white,
                        child: Icon(Icons.auto_awesome_rounded, color: Color(0xFF315B52)),
                      ),
                      const SizedBox(width: 14),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(_prediction!.emotion, style: const TextStyle(fontSize: 23, fontWeight: FontWeight.w800)),
                            const SizedBox(height: 3),
                            Text(
                              'Expression estimate · model score ${(_prediction!.score * 100).toStringAsFixed(1)}%',
                              style: TextStyle(color: const Color(0xFF1E302C).withValues(alpha: .68)),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                if (_prediction!.alternatives.isNotEmpty) ...[
                  const SizedBox(height: 10),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: const Color(0xFFF0EEE7),
                      borderRadius: BorderRadius.circular(18),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Other likely expressions', style: TextStyle(fontWeight: FontWeight.w700)),
                        const SizedBox(height: 8),
                        for (final option in _prediction!.alternatives.skip(1))
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 3),
                            child: Row(
                              children: [
                                Expanded(child: Text(option.emotion)),
                                Text('${(option.score * 100).toStringAsFixed(1)}%'),
                              ],
                            ),
                          ),
                        const SizedBox(height: 5),
                        Text(
                          'Relative model scores, not calibrated confidence.',
                          style: TextStyle(fontSize: 12, color: const Color(0xFF1E302C).withValues(alpha: .62)),
                        ),
                      ],
                    ),
                  ),
                ],
              ],
              const SizedBox(height: 18),
              Text(
                'Results are estimates from the image model and may not match how you feel.',
                style: TextStyle(fontSize: 13, height: 1.4, color: const Color(0xFF1E302C).withValues(alpha: .62)),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
