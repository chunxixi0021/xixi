import 'package:flutter/material.dart';
import '../services/api_service.dart';

class PublishKnowledgePage extends StatefulWidget {
  @override
  _PublishKnowledgePageState createState() => _PublishKnowledgePageState();
}

class _PublishKnowledgePageState extends State<PublishKnowledgePage> {
  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _contentController = TextEditingController();
  final _authorController = TextEditingController();
  bool _isLoading = false;
  
  void _publishArticle() async {
    if (_formKey.currentState!.validate()) {
      setState(() {
        _isLoading = true;
      });
      
      try {
        await ApiService.publishKnowledge(
          title: _titleController.text,
          content: _contentController.text,
          author: _authorController.text,
        );
        
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('科普文章发布成功!')),
        );
        
        // 返回上一页
        Navigator.pop(context);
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
        title: Text('发布科普文章'),
        backgroundColor: Colors.amber,
      ),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(
                controller: _titleController,
                decoration: InputDecoration(
                  labelText: '文章标题',
                  border: OutlineInputBorder(),
                  hintText: '请输入文章标题',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入文章标题';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _authorController,
                decoration: InputDecoration(
                  labelText: '作者',
                  border: OutlineInputBorder(),
                  hintText: '请输入作者姓名',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入作者姓名';
                  }
                  return null;
                },
              ),
              SizedBox(height: 16),
              TextFormField(
                controller: _contentController,
                decoration: InputDecoration(
                  labelText: '文章内容',
                  border: OutlineInputBorder(),
                  hintText: '请输入文章内容',
                  alignLabelWithHint: true,
                  contentPadding: EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                ),
                maxLines: 10,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return '请输入文章内容';
                  }
                  return null;
                },
              ),
              SizedBox(height: 30),
              ElevatedButton.icon(
                onPressed: _isLoading ? null : _publishArticle,
                icon: Icon(Icons.send),
                label: Text('发布文章'),
                style: ElevatedButton.styleFrom(
                backgroundColor: Colors.amber,
                padding: EdgeInsets.symmetric(horizontal: 32, vertical: 12),
                textStyle: TextStyle(fontSize: 16),
              ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
