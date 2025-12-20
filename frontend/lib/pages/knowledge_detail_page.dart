import 'package:flutter/material.dart';
import '../models/knowledge.dart';
import '../services/api_service.dart';

class KnowledgeDetailPage extends StatefulWidget {
  final int articleId;
  
  const KnowledgeDetailPage({Key? key, required this.articleId}) : super(key: key);
  
  @override
  _KnowledgeDetailPageState createState() => _KnowledgeDetailPageState();
}

class _KnowledgeDetailPageState extends State<KnowledgeDetailPage> {
  late Future<Knowledge> _futureArticle;
  bool _isLoading = false;
  
  @override
  void initState() {
    super.initState();
    _futureArticle = ApiService.getKnowledgeArticleDetail(widget.articleId);
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('科普文章详情'),
        backgroundColor: Colors.amber,
      ),
      body: FutureBuilder<Knowledge>(
        future: _futureArticle,
        builder: (context, snapshot) {
          if (snapshot.hasData) {
            Knowledge article = snapshot.data!;
            return SingleChildScrollView(
              padding: EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    article.title,
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  SizedBox(height: 10),
                  Row(
                    children: [
                      Text(
                        '作者: ${article.author}',
                        style: TextStyle(color: Colors.grey),
                      ),
                      SizedBox(width: 20),
                      Text(
                        '发布时间: ${article.createdAt}',
                        style: TextStyle(color: Colors.grey),
                      ),
                    ],
                  ),
                  SizedBox(height: 20),
                  Divider(),
                  SizedBox(height: 20),
                  Text(
                    article.content,
                    style: TextStyle(fontSize: 16, height: 1.8),
                  ),
                ],
              ),
            );
          } else if (snapshot.hasError) {
            return Center(
              child: Text('${snapshot.error}'),
            );
          }
          
          return Center(
            child: CircularProgressIndicator(),
          );
        },
      ),
    );
  }
}
