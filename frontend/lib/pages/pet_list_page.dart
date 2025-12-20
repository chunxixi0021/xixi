import 'package:flutter/material.dart';
import '../models/pet.dart';
import '../services/api_service.dart';
import 'pet_detail_page.dart';
import 'publish_pet_page.dart';

class PetListPage extends StatefulWidget {
  @override
  _PetListPageState createState() => _PetListPageState();
}

class _PetListPageState extends State<PetListPage> {
  late Future<List<Pet>> _futurePets;
  
  @override
  void initState() {
    super.initState();
    print('PetListPage initState called');
    _futurePets = ApiService.getPets();
    _futurePets.then((pets) {
      print('PetListPage pets loaded successfully: ${pets.length} pets');
    }).catchError((e) {
      print('PetListPage error loading pets: $e');
    });
  }
  
  void _refreshPets() {
    setState(() {
      _futurePets = ApiService.getPets();
    });
  }
  
  @override
  Widget build(BuildContext context) {
    print('PetListPage build called');
    return Scaffold(
      appBar: AppBar(
        title: Text('宠物列表'),
        backgroundColor: Colors.amber,
        actions: [
          IconButton(
            icon: Icon(Icons.add),
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => PublishPetPage()),
              ).then((value) {
                if (value == true) {
                  // 刷新宠物列表页面
                  _refreshPets();
                }
              });
            },
            tooltip: '发布宠物',
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () async {
          _refreshPets();
        },
        child: FutureBuilder<List<Pet>>(
          future: _futurePets,
          builder: (context, snapshot) {
            if (snapshot.hasData) {
              List<Pet> pets = snapshot.data!;
              return ListView.builder(
                itemCount: pets.length,
                itemBuilder: (context, index) {
                  Pet pet = pets[index];
                  return Card(
                    margin: EdgeInsets.all(10),
                    child: ListTile(
                      leading: CircleAvatar(
                          backgroundImage: pet.image != null && pet.image!.isNotEmpty
                              ? NetworkImage(pet.image!)
                              : null,
                          child: pet.image == null || pet.image!.isEmpty
                              ? Icon(pet.type == 'Dog' ? Icons.pets : Icons.pets)
                              : null,
                          backgroundColor: Colors.amber,
                          foregroundColor: Colors.white,
                        ),
                      title: Text(pet.name),
                      subtitle: Text('${pet.breed} - ${pet.age}岁'),
                      trailing: Text(
                        pet.status == 'available' ? '可领养' : 
                        pet.status == 'adopted' ? '已领养' : '已下架',
                        style: TextStyle(
                          color: pet.status == 'available' ? Colors.green : 
                                 pet.status == 'adopted' ? Colors.red : Colors.grey,
                        ),
                      ),
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => PetDetailPage(petId: pet.id),
                          ),
                        ).then((value) {
                          // 返回时刷新列表
                          _refreshPets();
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