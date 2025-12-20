class Knowledge {
  final int id;
  final String title;
  final String content;
  final String author;
  final String createdAt;
  
  Knowledge({
    required this.id,
    required this.title,
    required this.content,
    required this.author,
    required this.createdAt,
  });
  
  factory Knowledge.fromJson(Map<String, dynamic> json) {
    return Knowledge(
      id: json['id'],
      title: json['title'],
      content: json['content'],
      author: json['author'],
      createdAt: json['created_at'],
    );
  }
  
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'content': content,
      'author': author,
      'created_at': createdAt,
    };
  }
}
