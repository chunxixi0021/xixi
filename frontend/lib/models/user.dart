class User {
  final int id;
  final String email;
  final String username;
  final String createdAt;
  
  User({
    required this.id,
    required this.email,
    required this.username,
    required this.createdAt,
  });
  
  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      email: json['email'],
      username: json['username'],
      createdAt: json['created_at'] ?? DateTime.now().toIso8601String(),
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'username': username,
      'created_at': createdAt,
    };
  }
}
