import 'package:flutter/material.dart';
import '../models/pet.dart';
import '../services/api_service.dart';

class PetDetailPage extends StatefulWidget {
  final int petId;
  
  const PetDetailPage({Key? key, required this.petId}) : super(key: key);
  
  @override
  _PetDetailPageState createState() => _PetDetailPageState();
}

class _PetDetailPageState extends State<PetDetailPage> {
  late Future<Pet> _futurePet;
  bool _isLoading = false;
  
  @override
  void initState() {
    super.initState();
    _futurePet = ApiService.getPetDetail(widget.petId);
  }
  
  void _toggleCollection(Pet pet) async {
    setState(() {
      _isLoading = true;
    });
    
    try {
      // 假设当前用户ID为1
      await ApiService.toggleCollection(pet.id, 1);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('收藏状态已更新')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('操作失败: $e')),
      );
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }
  
  void _submitApplication(Pet pet) async {
    setState(() {
      _isLoading = true;
    });
    
    try {
      // 假设当前用户信息
      await ApiService.submitApplication(
        petId: pet.id,
        userId: 1,
        userName: '测试用户',
        phone: '13800138000',
        address: '北京市朝阳区',
        reason: '我很喜欢这只宠物，有足够的时间和精力照顾它。',
      );
      
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('领养申请已提交')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('申请提交失败: $e')),
      );
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }
  
  void _offShelfPet(Pet pet) async {
    setState(() {
      _isLoading = true;
    });
    
    try {
      await ApiService.offShelfPet(pet.id);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('宠物已下架')),
      );
      // 更新宠物状态
      setState(() {
        _futurePet = ApiService.getPetDetail(widget.petId);
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('下架失败: $e')),
      );
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('宠物详情'),
        backgroundColor: Colors.amber,
      ),
      body: FutureBuilder<Pet>(
        future: _futurePet,
        builder: (context, snapshot) {
          if (snapshot.hasData) {
            Pet pet = snapshot.data!;
            return SingleChildScrollView(
              padding: EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Center(
                    child: CircleAvatar(
                      radius: 60,
                      backgroundImage: pet.image != null && pet.image!.isNotEmpty
                          ? NetworkImage(pet.image!)
                          : null,
                      child: pet.image == null || pet.image!.isEmpty
                          ? Icon(
                              pet.type == 'Dog' ? Icons.pets : Icons.pets,
                              size: 60,
                            )
                          : null,
                      backgroundColor: Colors.amber,
                      foregroundColor: Colors.white,
                    ),
                  ),
                  SizedBox(height: 20),
                  Text(
                    pet.name,
                    style: TextStyle(
                      fontSize: 28,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  SizedBox(height: 10),
                  Row(
                    children: [
                      Text('${pet.breed} - ${pet.age}岁'),
                      SizedBox(width: 10),
                      Container(
                        padding: EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                        decoration: BoxDecoration(
                          color: pet.status == 'available' ? Colors.green : 
                                 pet.status == 'adopted' ? Colors.red : Colors.grey,
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(
                          pet.status == 'available' ? '可领养' : 
                          pet.status == 'adopted' ? '已领养' : '已下架',
                          style: TextStyle(color: Colors.white),
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 20),
                  Text(
                    '宠物描述',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  SizedBox(height: 10),
                  Text(pet.description),
                  SizedBox(height: 30),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                    children: [
                      ElevatedButton.icon(
                        onPressed: _isLoading ? null : () => _toggleCollection(pet),
                        icon: Icon(Icons.favorite),
                        label: Text('收藏'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.red,
                        ),
                      ),
                      ElevatedButton.icon(
                        onPressed: pet.status == 'available' && !_isLoading 
                            ? () => _submitApplication(pet) 
                            : null,
                        icon: Icon(Icons.handshake),
                        label: Text('领养申请'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.green,
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 20),
                  ElevatedButton.icon(
                    onPressed: _isLoading ? null : () => _offShelfPet(pet),
                    icon: Icon(Icons.close),
                    label: Text('下架宠物'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.grey,
                    ),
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