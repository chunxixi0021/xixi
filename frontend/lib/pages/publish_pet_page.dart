import 'package:flutter/material.dart';
import 'dart:io';
import 'package:image_picker/image_picker.dart';
import '../services/api_service.dart';

class PublishPetPage extends StatefulWidget {
  @override
  _PublishPetPageState createState() => _PublishPetPageState();
}

class _PublishPetPageState extends State<PublishPetPage> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();
  final _typeController = TextEditingController();
  final _ageController = TextEditingController();
  final _breedController = TextEditingController();
  final _descriptionController = TextEditingController();
  bool _isLoading = false;
  File? _selectedImage;
  final _imagePicker = ImagePicker();
  
  Future<void> _pickImage() async {
    final pickedFile = await _imagePicker.pickImage(
      source: ImageSource.gallery,
      imageQuality: 80,
    );
    
    if (pickedFile != null) {
      setState(() {
        _selectedImage = File(pickedFile.path);
      });
    }
  }
  
  void _publishPet() async {
    if (_formKey.currentState!.validate()) {
      setState(() {
        _isLoading = true;
      });
      
      try {
        await ApiService.publishPet(
          name: _nameController.text,
          type: _typeController.text,
          age: int.parse(_ageController.text),
          breed: _breedController.text,
          description: _descriptionController.text,
          imageFile: _selectedImage,
        );
        
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('宠物发布成功!')),
        );
        
        // 返回上一页并刷新列表
        Navigator.pop(context, true);
      } catch (e) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('发布失败: $e')),
        );
      } finally {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('发布宠物'),
        backgroundColor: Colors.amber,
      ),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(
                controller: _nameController,
                decoration: InputDecoration(
                  labelText: '宠物名称',
                  border: OutlineInputBorder(),
                  hintText: '请输入宠物名称',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入宠物名称';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              // 图片上传区域
              GestureDetector(
                onTap: _pickImage,
                child: Container(
                  width: double.infinity,
                  height: 200,
                  decoration: BoxDecoration(
                    border: Border.all(width: 2, color: Colors.grey),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: _selectedImage != null
                      ? Image.file(
                          _selectedImage!,
                          fit: BoxFit.cover,
                        )
                      : Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.add_a_photo, size: 48, color: Colors.grey),
                            SizedBox(height: 8),
                            Text('点击选择宠物图片', style: TextStyle(color: Colors.grey)),
                          ],
                        ),
                ),
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _typeController,
                decoration: InputDecoration(
                  labelText: '宠物类型',
                  border: OutlineInputBorder(),
                  hintText: '例如: Dog 或 Cat',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入宠物类型';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _ageController,
                decoration: InputDecoration(
                  labelText: '年龄',
                  border: OutlineInputBorder(),
                  hintText: '请输入宠物年龄',
                ),
                keyboardType: TextInputType.number,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入宠物年龄';
                  }
                  if (int.tryParse(value) == null) {
                    return '请输入有效的年龄数字';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _breedController,
                decoration: InputDecoration(
                  labelText: '品种',
                  border: OutlineInputBorder(),
                  hintText: '请输入宠物品种',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入宠物品种';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _descriptionController,
                decoration: InputDecoration(
                  labelText: '描述',
                  border: OutlineInputBorder(),
                  hintText: '请输入宠物描述信息',
                  alignLabelWithHint: true,
                  contentPadding: EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                ),
                maxLines: 5,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入宠物描述';
                  }
                  return null;
                },
              ),
              SizedBox(height: 32),
              ElevatedButton(
                onPressed: _isLoading ? null : _publishPet,
                child: _isLoading ? CircularProgressIndicator(color: Colors.white) : Text('发布宠物'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.amber,
                  padding: EdgeInsets.symmetric(horizontal: 40, vertical: 12),
                  textStyle: TextStyle(fontSize: 18),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}