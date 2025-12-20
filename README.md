# 宠物领养平台项目启动步骤

## 项目结构
```
lab01/
├── backend/      # Flask后端服务
└── frontend/     # Flutter前端应用
```

## 一、启动后端服务

### 1. 进入后端目录
```bash
cd e:\fluend\lab01\backend
```

### 2. 激活虚拟环境
```bash
.\venv\Scripts\Activate.ps1
```

### 3. 启动Flask服务器
```bash
python app.py
```

### 4. 验证后端服务
后端服务将运行在 http://localhost:5000
可以通过访问 http://localhost:5000/api/pet/pets 验证服务是否正常运行

## 二、启动前端应用

### 开发环境启动（推荐用于开发和调试）

#### 1. 进入前端目录
```bash
cd e:\fluend\lab01\frontend
```

#### 2. 启动开发服务器
```bash
flutter run -d chrome
```

#### 3. 访问前端应用
Flutter将自动打开Chrome浏览器，应用将运行在类似 http://localhost:61234/ 这样的地址（端口号可能会变化）

### 生产环境构建和启动（用于部署或展示）

#### 1. 进入前端目录
```bash
cd e:\fluend\lab01\frontend
```

#### 2. 构建Web版本
```bash
flutter build web
```

#### 3. 启动HTTP服务器
进入构建后的目录并启动服务器：
```bash
cd build\web
python -m http.server 8000
```

#### 4. 访问前端应用
前端应用将运行在 http://localhost:8000

## 三、使用应用

1. 打开浏览器，访问 http://localhost:8000
2. 通过底部导航栏可以在"宠物列表"和"宠物科普"两个功能之间切换
3. 在"宠物科普"页面，可以查看所有科普文章、查看文章详情以及发布新的科普文章
4. 在"发布宠物"页面，可以发布新的宠物信息

## 四、API端点

### 后端API端点
- `GET /api/pet/pets` - 获取所有宠物列表
- `GET /api/pet/<id>` - 获取宠物详情
- `POST /api/pet/pets` - 发布新宠物
- `GET /api/knowledge` - 获取所有科普文章
- `GET /api/knowledge/<id>` - 获取科普文章详情
- `POST /api/knowledge/add` - 发布科普文章

## 五、开发环境要求

### 后端
- Python 3.8+
- Flask 2.0+
- Flask-RESTful
- Flask-CORS

### 前端
- Flutter 3.0+
- Dart 2.17+
- Chrome浏览器（用于Web开发）

## 六、常见问题

### 1. 前端无法连接到后端
确保：
- 后端服务正在运行
- 前端API配置中的baseUrl正确（应该是http://localhost:5000）

### 2. 构建失败
尝试清理缓存后重新构建：
```bash
flutter clean
flutter build web
```

### 3. HTTP服务器无法启动
确保端口8000没有被其他程序占用，或者使用其他端口：
```bash
python -m http.server 8080
```


图片访问方式 ：上传成功后，系统会生成一个可访问的 URL，格式为 http://172.19.88.62:5000/uploads/图片文件名 ，通过这个 URL 可以在浏览器中直接查看图片。