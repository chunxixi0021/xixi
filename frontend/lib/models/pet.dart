class Pet {
  final int id;
  final String name;
  final String type;
  final int age;
  final String breed;
  final String description;
  final String status;
  final String createdAt;
  final String? image;
  
  Pet({
    required this.id,
    required this.name,
    required this.type,
    required this.age,
    required this.breed,
    required this.description,
    required this.status,
    required this.createdAt,
    this.image,
  });
  
  factory Pet.fromJson(Map<String, dynamic> json) {
    return Pet(
      id: json['id'],
      name: json['name'],
      type: json['type'],
      age: json['age'],
      breed: json['breed'],
      description: json['description'],
      status: json['status'],
      createdAt: json['created_at'],
      image: json['image'],
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'type': type,
      'age': age,
      'breed': breed,
      'description': description,
      'status': status,
      'created_at': createdAt,
      'image': image,
    };
  }
}