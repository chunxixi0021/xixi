import 'package:flutter/material.dart';
import '../models/knowledge.dart';
import '../services/api_service.dart';
import 'knowledge_detail_page.dart';
import 'publish_knowledge_page.dart';

class KnowledgeListPage extends StatefulWidget {
  @override
  _KnowledgeListPageState createState() => _KnowledgeListPageState();
}

class _KnowledgeListPageState extends State<KnowledgeListPage> {
  late Future<List<Knowledge>> _futureArticles;
  
  @override
  void initState() {
    super.initState();
    print('KnowledgeListPage initState called');
    _futureArticles = ApiService.getKnowledgeArticles();
  }
  
  void _refreshArticles() {
    setState(() {
      _futureArticles = ApiService.getKnowledgeArticles();
    });
  }
  
  @override
  Widget build(BuildContext context) {
    print('KnowledgeListPage build called');
    return Scaffold(
      body: RefreshIndicator(
        onRefresh: () async {
          _refreshArticles();
        },
        child: FutureBuilder<List<Knowledge>>(
          future: _futureArticles,
          builder: (context, snapshot) {
            print('KnowledgeListPage FutureBuilder state: ${snapshot.connectionState}, hasData: ${snapshot.hasData}, hasError: ${snapshot.hasError}');
            if (snapshot.hasError) {
              print('KnowledgeListPage FutureBuilder error: ${snapshot.error}');
            }
            if (snapshot.hasData) {
              List<Knowledge> articles = snapshot.data!;
              return ListView.builder(
                itemCount: articles.length,
                itemBuilder: (context, index) {
                  Knowledge article = articles[index];
                  return Card(
                    margin: EdgeInsets.all(10),
                    child: ListTile(
                      leading: Icon(
                        Icons.article,
                        size: 36,
                        color: Colors.amber,
                      ),
                      title: Text(
                        article.title,
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      subtitle: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          SizedBox(height: 5),
                          Text(
                            article.content.length > 100
                                ? '${article.content.substring(0, 100)}...'
                                : article.content,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                          ),
                          SizedBox(height: 5),
                          Text(
                            '作者: ${article.author} | ${article.createdAt.substring(0, 10)}',
                            style: TextStyle(fontSize: 12, color: Colors.grey),
                          ),
                        ],
                      ),
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => KnowledgeDetailPage(articleId: article.id),
                          ),
                        ).then((value) {
                          // 返回时刷新列表
                          _refreshArticles();
                        });
                      },
                    ),
                  );
                },
              );
            } else if (snapshot.hasError) {
              return Center(
                child: Text('${snapshot.error}'),
              );
            }
            
            // 默认显示加载指示器
            return Center(
              child: CircularProgressIndicator(),
            );
          },
        ),
      ),
    );
  }
}
