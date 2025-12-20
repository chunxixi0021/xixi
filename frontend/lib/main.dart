import 'package:flutter/material.dart';
import 'pages/pet_list_page.dart';
import 'pages/knowledge_list_page.dart';
import 'pages/cost_calculator_page.dart';
import 'pages/publish_knowledge_page.dart';
import 'pages/publish_pet_page.dart';
import 'pages/register_page.dart';
import 'pages/login_page.dart';
import 'services/api_service.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  // This widget is the root of your application.
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '宠物领养平台',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.amber),
        useMaterial3: true,
      ),
      home: MainPage(),
    );
  }
}

class MainPage extends StatefulWidget {
  @override
  _MainPageState createState() => _MainPageState();
}

class _MainPageState extends State<MainPage> {
  int _currentIndex = 0;
  final List<Widget> _pages = [
    PetListPage(),
    KnowledgeListPage(),
    PublishPetPage(),
    CostCalculatorPage(),
  ];
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('宠物领养平台'),
        backgroundColor: Colors.amber,
        actions: [
          if (_currentIndex == 0)
            IconButton(
              icon: Icon(Icons.add),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => PublishPetPage()),
                ).then((value) {
                  if (value == true) {
                    // 刷新宠物列表页面
                    setState(() {});
                  }
                });
              },
              tooltip: '发布宠物',
            ),
          if (_currentIndex == 1)
            IconButton(
              icon: Icon(Icons.add),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => PublishKnowledgePage()),
                ).then((value) {
                  if (value == true) {
                    // 刷新宠物科普页面
                    setState(() {});
                  }
                });
              },
              tooltip: '发布科普文章',
            ),
          if (ApiService.isLoggedIn) ...[
            Padding(
              padding: EdgeInsets.symmetric(horizontal: 8),
              child: Text(
                '欢迎, ${ApiService.currentUser?.username}',
                style: TextStyle(color: Colors.white),
              ),
            ),
            IconButton(
              icon: Icon(Icons.logout),
              onPressed: () {
                ApiService.logout();
                setState(() {});
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(content: Text('已登出')),
                );
              },
              tooltip: '登出',
            ),
          ] else ...[
            IconButton(
              icon: Icon(Icons.login),
              onPressed: () async {
                bool? loggedIn = await Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => LoginPage()),
                );
                if (loggedIn == true) {
                  setState(() {});
                }
              },
              tooltip: '登录',
            ),
          ],
        ],
      ),
      body: _pages[_currentIndex],
      bottomNavigationBar: BottomNavigationBar(
        type: BottomNavigationBarType.fixed,
        currentIndex: _currentIndex,
        onTap: (index) {
          setState(() {
            _currentIndex = index;
          });
        },
        items: [
          BottomNavigationBarItem(
            icon: Icon(Icons.pets),
            label: '宠物列表',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.article),
            label: '宠物科普',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.add_circle),
            label: '发布宠物',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.calculate),
            label: '成本计算',
          ),
        ],
        selectedItemColor: Colors.amber,
        unselectedItemColor: Colors.grey,
      ),
    );
  }
}