import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import '../models/pet.dart';
import '../models/knowledge.dart';
import '../models/user.dart';

class ApiService {
  static const String baseUrl = 'http://localhost:5000';
  static String? authToken;
  static User? currentUser;
  
  // 获取所有宠物
  static Future<List<Pet>> getPets() async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/api/pet/pets'));
      print('getPets response status: ${response.statusCode}');
      print('getPets response body: ${response.body}');
      
      if (response.statusCode == 200) {
        List jsonResponse = json.decode(response.body);
        return jsonResponse.map((pet) => Pet.fromJson(pet)).toList();
      } else {
        print('Failed to load pets, status: ${response.statusCode}');
        throw Exception('Failed to load pets');
      }
    } catch (e) {
      print('Error loading pets: $e');
      rethrow;
    }
  }
  
  // 发布宠物
  static Future<Pet> publishPet({
    required String name,
    required String type,
    required int age,
    required String breed,
    required String description,
    File? imageFile,
  }) async {
    var request = http.MultipartRequest('POST', Uri.parse('$baseUrl/api/pet/pets'));
    
    // 添加文本字段
    request.fields['name'] = name;
    request.fields['type'] = type;
    request.fields['age'] = age.toString();
    request.fields['breed'] = breed;
    request.fields['description'] = description;
    
    // 添加图片文件
    if (imageFile != null) {
      // 使用Platform.pathSeparator确保在所有平台上都能正确处理路径
      final fileName = imageFile.path.split(Platform.pathSeparator).last;
      request.files.add(await http.MultipartFile.fromPath('image', imageFile.path));
    }
    
    // 发送请求
    final response = await request.send();
    final responseString = await response.stream.bytesToString();
    
    if (response.statusCode == 201) {
      return Pet.fromJson(json.decode(responseString));
    } else {
      throw Exception('Failed to publish pet: $responseString');
    }
  }
  
  // 获取宠物详情
  static Future<Pet> getPetDetail(int petId) async {
    final response = await http.get(Uri.parse('$baseUrl/api/pet/$petId'));
    
    if (response.statusCode == 200) {
      return Pet.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to load pet detail');
    }
  }
  
  // 更新宠物信息
  static Future<Pet> updatePet(int petId, Map<String, dynamic> data) async {
    final response = await http.put(
      Uri.parse('$baseUrl/api/pet/$petId'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode(data),
    );
    
    if (response.statusCode == 200) {
      return Pet.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to update pet');
    }
  }
  
  // 下架宠物
  static Future<void> offShelfPet(int petId) async {
    await updatePet(petId, {'status': 'off_shelf'});
  }
  
  // 删除宠物
  static Future<void> deletePet(int petId) async {
    final response = await http.delete(Uri.parse('$baseUrl/api/pet/$petId'));
    
    if (response.statusCode != 200) {
      throw Exception('Failed to delete pet');
    }
  }
  
  // 收藏/取消收藏宠物
  static Future<void> toggleCollection(int petId, int userId) async {
    final response = await http.put(
      Uri.parse('$baseUrl/api/pet/colect/$petId'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode({'user_id': userId}),
    );
    
    if (response.statusCode != 200) {
      throw Exception('Failed to toggle collection');
    }
  }
  
  // 提交领养申请
  static Future<void> submitApplication({
    required int petId,
    required int userId,
    required String userName,
    required String phone,
    required String address,
    required String reason,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/apply/'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode({
        'pet_id': petId,
        'user_id': userId,
        'user_name': userName,
        'phone': phone,
        'address': address,
        'reason': reason,
      }),
    );
    
    if (response.statusCode != 201) {
      throw Exception('Failed to submit application');
    }
  }
  
  // 发布科普文章
  static Future<Knowledge> publishKnowledge({
    required String title,
    required String content,
    required String author,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/knowledge/add'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode({
        'title': title,
        'content': content,
        'author': author,
      }),
    );
    
    if (response.statusCode == 201) {
      return Knowledge.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to publish knowledge article');
    }
  }
  
  // 获取所有科普文章
  static Future<List<Knowledge>> getKnowledgeArticles() async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/api/knowledge/'));
      print('getKnowledgeArticles response status: ${response.statusCode}');
      print('getKnowledgeArticles response body: ${response.body}');
      
      if (response.statusCode == 200) {
        List jsonResponse = json.decode(response.body);
        print('getKnowledgeArticles parsed articles: ${jsonResponse.length}');
        return jsonResponse.map((article) => Knowledge.fromJson(article)).toList();
      } else {
        print('Failed to load knowledge articles, status: ${response.statusCode}');
        throw Exception('Failed to load knowledge articles, status: ${response.statusCode}');
      }
    } catch (e) {
      print('Error loading knowledge articles: $e');
      rethrow;
    }
  }
  
  // 获取科普文章详情
  static Future<Knowledge> getKnowledgeArticleDetail(int articleId) async {
    final response = await http.get(Uri.parse('$baseUrl/api/knowledge/$articleId'));
    
    if (response.statusCode == 200) {
      return Knowledge.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to load knowledge article detail');
    }
  }
  
  // 用户注册
  static Future<Map<String, dynamic>> register(String email, String password, String username) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/user/register'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode({
        'email': email,
        'password': password,
        'username': username,
      }),
    );
    
    final Map<String, dynamic> result = json.decode(response.body);
    if (response.statusCode == 200) {
      return {'success': true, 'message': result['message']};
    } else {
      return {'success': false, 'message': result['message']};
    }
  }
  
  // 用户登录
  static Future<Map<String, dynamic>> login(String email, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/user/login'),
      headers: <String, String>{
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: jsonEncode({
        'email': email,
        'password': password,
      }),
    );
    
    final Map<String, dynamic> result = json.decode(response.body);
    if (response.statusCode == 200) {
      // 存储认证token和用户信息
      authToken = result['token'];
      currentUser = User.fromJson(result['user']);
      return {'success': true, 'message': result['message']};
    } else {
      return {'success': false, 'message': result['message']};
    }
  }
  
  // 用户登出
  static void logout() {
    authToken = null;
    currentUser = null;
  }
  
  // 检查用户是否已登录
  static bool get isLoggedIn => authToken != null;
  
  // 获取带认证头的请求头
  static Map<String, String> getAuthHeaders() {
    Map<String, String> headers = {
      'Content-Type': 'application/json; charset=UTF-8',
    };
    if (authToken != null) {
      headers['Authorization'] = 'Bearer $authToken';
    }
    return headers;
  }
}