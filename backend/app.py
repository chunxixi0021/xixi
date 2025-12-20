from flask import Flask, request, jsonify, send_from_directory
from flask_restx import Api, Resource, fields
from flask_cors import CORS
import bcrypt
import jwt
import datetime
from functools import wraps
import os

app = Flask(__name__)

# 配置CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# 初始化Api，添加Swagger配置
api = Api(
    app,
    version='1.0',
    title='宠物领养平台API',
    description='宠物领养平台的后端API接口文档',
    doc='/swagger/',  # Swagger文档的访问路径
    prefix='/api'  # API前缀
)

# 内存存储数据
pets = []
collections = []
applications = []
knowledge_articles = []
users = []

# 宠物ID计数器
pet_id_counter = 1
# 申请ID计数器
application_id_counter = 1
# 科普文章ID计数器
knowledge_id_counter = 1
# 用户ID计数器
user_id_counter = 1

# JWT配置
app.config['SECRET_KEY'] = 'your-secret-key-here'  # 在生产环境中应该使用更安全的密钥
app.config['JWT_EXPIRATION_DELTA'] = datetime.timedelta(days=7)

# JWT认证装饰器
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # 从请求头获取token
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(' ')[1]  # 去掉Bearer前缀
        
        if not token:
            return {'message': 'Token is missing!'}, 401
        
        try:
            # 解码token
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = next((user for user in users if user['email'] == data['email']), None)
            if not current_user:
                return {'message': 'User not found!'}, 401
        except jwt.ExpiredSignatureError:
            return {'message': 'Token has expired!'}, 401
        except jwt.InvalidTokenError:
            return {'message': 'Token is invalid!'}, 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# 定义命名空间
ns_user = api.namespace('user', description='用户相关操作')
ns_pet = api.namespace('pet', description='宠物相关操作')
ns_collection = api.namespace('pet/colect', description='收藏相关操作')
ns_apply = api.namespace('apply', description='领养申请相关操作')
ns_knowledge = api.namespace('knowledge', description='宠物科普相关操作')

# 定义数据模型
user_model = api.model('User', {
    'id': fields.Integer(readonly=True, description='用户ID'),
    'email': fields.String(required=True, description='用户邮箱'),
    'username': fields.String(required=True, description='用户名'),
    'password': fields.String(required=True, description='密码'),
    'created_at': fields.String(readonly=True, description='创建时间')
})

pet_model = api.model('Pet', {
    'id': fields.Integer(readonly=True, description='宠物ID'),
    'name': fields.String(required=True, description='宠物名称'),
    'type': fields.String(required=True, description='宠物类型'),
    'age': fields.Integer(required=True, description='宠物年龄'),
    'breed': fields.String(required=True, description='宠物品种'),
    'description': fields.String(required=True, description='宠物描述'),
    'status': fields.String(readonly=True, description='宠物状态'),
    'created_at': fields.String(readonly=True, description='发布时间')
})

collection_model = api.model('Collection', {
    'user_id': fields.Integer(required=True, description='用户ID'),
    'pet_id': fields.Integer(required=True, description='宠物ID')
})

apply_model = api.model('Apply', {
    'id': fields.Integer(readonly=True, description='申请ID'),
    'pet_id': fields.Integer(required=True, description='宠物ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'user_name': fields.String(required=True, description='用户名'),
    'phone': fields.String(required=True, description='电话号码'),
    'address': fields.String(required=True, description='地址'),
    'reason': fields.String(required=True, description='领养理由'),
    'status': fields.String(readonly=True, description='申请状态'),
    'created_at': fields.String(readonly=True, description='申请时间')
})

knowledge_model = api.model('Knowledge', {
    'id': fields.Integer(readonly=True, description='文章ID'),
    'title': fields.String(required=True, description='文章标题'),
    'content': fields.String(required=True, description='文章内容'),
    'author': fields.String(required=True, description='作者'),
    'created_at': fields.String(readonly=True, description='发布时间')
})

# 用户注册资源类
@ns_user.route('/register')
class UserRegisterResource(Resource):
    @api.expect(user_model)
    @api.response(201, '注册成功')
    @api.response(400, '参数错误')
    def post(self):
        """用户注册"""
        data = request.get_json()
        
        # 验证输入
        if not data or not data.get('email') or not data.get('password') or not data.get('username'):
            return {'message': '邮箱、密码和用户名不能为空'}, 400
        
        # 检查邮箱是否已被注册
        if any(user['email'] == data['email'] for user in users):
            return {'message': '邮箱已被注册'}, 400
        
        # 密码哈希
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
        
        # 创建新用户
        global user_id_counter
        user = {
            'id': user_id_counter,
            'email': data['email'],
            'username': data['username'],
            'password': hashed_password.decode('utf-8'),
            'created_at': datetime.datetime.utcnow().isoformat()
        }
        
        users.append(user)
        user_id_counter += 1
        
        return {'message': '注册成功'}, 201

# 用户登录资源类
@ns_user.route('/login')
class UserLoginResource(Resource):
    @api.expect(api.model('Login', {
        'email': fields.String(required=True, description='用户邮箱'),
        'password': fields.String(required=True, description='密码')
    }))
    @api.response(200, '登录成功')
    @api.response(400, '参数错误')
    @api.response(401, '认证失败')
    def post(self):
        """用户登录"""
        data = request.get_json()
        
        # 验证输入
        if not data or not data.get('email') or not data.get('password'):
            return {'message': '邮箱和密码不能为空'}, 400
        
        # 查找用户
        user = next((user for user in users if user['email'] == data['email']), None)
        if not user:
            return {'message': '邮箱或密码错误'}, 401
        
        # 验证密码
        if not bcrypt.checkpw(data['password'].encode('utf-8'), user['password'].encode('utf-8')):
            return {'message': '邮箱或密码错误'}, 401
        
        # 生成JWT token
        token = jwt.encode({
            'email': user['email'],
            'exp': datetime.datetime.utcnow() + app.config['JWT_EXPIRATION_DELTA']
        }, app.config['SECRET_KEY'])
        
        return {
            'message': '登录成功',
            'token': token,
            'user': {
                'id': user['id'],
                'email': user['email'],
                'username': user['username']
            }
        }, 200

# 宠物资源类
@ns_pet.route('/<int:pet_id>')
class PetResource(Resource):
    @api.response(200, '获取宠物详情成功', pet_model)
    @api.response(404, '宠物不存在')
    def get(self, pet_id):
        """获取宠物详情"""
        # 获取宠物详情
        pet = next((p for p in pets if p['id'] == pet_id), None)
        if pet:
            return pet
        return {'message': '宠物不存在'}, 404
    
    @api.expect(pet_model)
    @api.response(200, '更新宠物信息成功', pet_model)
    @api.response(404, '宠物不存在')
    def put(self, pet_id):
        """更新宠物信息或下架宠物"""
        pet = next((p for p in pets if p['id'] == pet_id), None)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        data = request.get_json()
        
        # 如果是下架操作
        if 'status' in data and data['status'] == 'off_shelf':
            pet['status'] = 'off_shelf'
            return pet
        
        # 更新宠物信息
        if 'name' in data:
            pet['name'] = data['name']
        if 'type' in data:
            pet['type'] = data['type']
        if 'age' in data:
            pet['age'] = data['age']
        if 'breed' in data:
            pet['breed'] = data['breed']
        if 'description' in data:
            pet['description'] = data['description']
        if 'status' in data and data['status'] in ['available', 'adopted', 'off_shelf']:
            pet['status'] = data['status']
            
        return pet
    
    @api.response(200, '删除宠物成功')
    @api.response(404, '宠物不存在')
    def delete(self, pet_id):
        """删除宠物信息"""
        # 删除宠物信息
        global pets
        pet = next((p for p in pets if p['id'] == pet_id), None)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        pets = [p for p in pets if p['id'] != pet_id]
        return {'message': '宠物已删除'}

# 宠物列表资源类
@ns_pet.route('/pets')
class PetListResource(Resource):
    @api.response(200, '获取宠物列表成功', [pet_model])
    def get(self):
        """获取宠物列表"""
        # 获取宠物列表
        return pets
    
    @api.expect(pet_model)
    @api.response(201, '发布宠物成功', pet_model)
    @api.response(400, '参数错误')
    def post(self):
        """发布宠物"""
        # 添加新宠物
        global pet_id_counter
        
        # 处理表单数据（支持Multipart请求）
        if 'multipart/form-data' in request.content_type:
            data = {
                'name': request.form.get('name', 'Unknown'),
                'type': request.form.get('type', 'Dog'),
                'age': int(request.form.get('age', 1)),
                'breed': request.form.get('breed', 'Unknown'),
                'description': request.form.get('description', '')
            }
            # 获取图片文件
            image = request.files.get('image')
        else:
            # 传统JSON请求
            data = request.get_json()
            image = None
        
        name = data.get('name', 'Unknown')
        type = data.get('type', 'Dog')
        age = data.get('age', 1)
        breed = data.get('breed', 'Unknown')
        description = data.get('description', '')
        
        # 处理图片
        image_url = None
        if image:
            # 确保uploads目录存在
            if not os.path.exists('uploads'):
                os.makedirs('uploads')
            
            # 保存图片到uploads目录
            image_path = os.path.join('uploads', image.filename)
            image.save(image_path)
            
            # 生成可访问的URL
            image_url = f"http://172.19.88.56:5000/uploads/{image.filename}"
        
        pet = {
            'id': pet_id_counter,
            'name': name,
            'type': type,
            'age': age,
            'breed': breed,
            'description': description,
            'image': image_url,
            'status': 'available',
            'created_at': '2023-10-01T00:00:00Z'
        }
        
        pets.append(pet)
        pet_id_counter += 1
        
        return pet, 201

# 宠物收藏资源类
@ns_collection.route('/<int:pet_id>')
class PetCollectionResource(Resource):
    @api.expect(collection_model)
    @api.response(200, '收藏/取消收藏成功')
    @api.response(400, '参数错误')
    @api.response(404, '宠物不存在')
    def put(self, pet_id):
        """收藏/取消收藏宠物"""
        # 收藏/取消收藏宠物
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return {'message': '用户ID不能为空'}, 400
            
        # 检查宠物是否存在
        pet = next((p for p in pets if p['id'] == pet_id), None)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 检查是否已经收藏
        collection = next((c for c in collections if c['user_id'] == user_id and c['pet_id'] == pet_id), None)
        
        if collection:
            # 取消收藏
            collections.remove(collection)
            return {'message': '已取消收藏'}
        else:
            # 添加收藏
            collections.append({'user_id': user_id, 'pet_id': pet_id})
            return {'message': '已收藏'}

# 领养申请资源类
@ns_apply.route('/')
class ApplyResource(Resource):
    @api.expect(apply_model)
    @api.response(201, '提交领养申请成功', apply_model)
    @api.response(400, '参数错误')
    @api.response(404, '宠物不存在')
    def post(self):
        """提交领养申请"""
        # 提交领养申请
        global application_id_counter
        
        data = request.get_json()
        pet_id = data.get('pet_id')
        user_id = data.get('user_id')
        user_name = data.get('user_name')
        phone = data.get('phone')
        address = data.get('address')
        reason = data.get('reason')
        
        # 验证必填字段
        if not all([pet_id, user_id, user_name, phone, address, reason]):
            return {'message': '所有字段都是必填的'}, 400
            
        # 检查宠物是否存在
        pet = next((p for p in pets if p['id'] == pet_id), None)
        if not pet:
            return {'message': '宠物不存在'}, 404
            
        # 检查宠物是否可领养
        if pet['status'] != 'available':
            return {'message': '该宠物不可领养'}, 400
            
        # 创建领养申请
        application = {
            'id': application_id_counter,
            'pet_id': pet_id,
            'user_id': user_id,
            'user_name': user_name,
            'phone': phone,
            'address': address,
            'reason': reason,
            'status': 'pending',  # 待处理状态
            'created_at': '2023-10-01T00:00:00Z'  # 模拟创建时间
        }
        
        applications.append(application)
        application_id_counter += 1
        
        return application, 201

# 科普文章资源类
@ns_knowledge.route('/<int:article_id>')
@ns_knowledge.route('/')
class KnowledgeResource(Resource):
    @api.response(200, '获取科普文章成功', [knowledge_model])
    @api.response(404, '科普文章不存在')
    def get(self, article_id=None):
        """获取科普文章列表或单篇文章"""
        if article_id:
            # 获取单篇科普文章详情
            article = next((a for a in knowledge_articles if a['id'] == article_id), None)
            if article:
                return article
            return {'message': '科普文章不存在'}, 404
        else:
            # 获取所有科普文章
            return knowledge_articles

@ns_knowledge.route('/add')
class KnowledgeAddResource(Resource):
    @api.expect(knowledge_model)
    @api.response(201, '发布科普文章成功', knowledge_model)
    @api.response(400, '参数错误')
    def post(self):
        """发布科普文章"""
        # 发布科普文章
        global knowledge_id_counter
        
        data = request.get_json()
        title = data.get('title')
        content = data.get('content')
        author = data.get('author')
        
        # 验证必填字段
        if not all([title, content, author]):
            return {'message': '标题、内容和作者都是必填的'}, 400
            
        # 创建科普文章
        article = {
            'id': knowledge_id_counter,
            'title': title,
            'content': content,
            'author': author,
            'created_at': '2023-10-01T00:00:00Z'  # 模拟创建时间
        }
        
        knowledge_articles.append(article)
        knowledge_id_counter += 1
        
        return article, 201

# 添加一些测试数据
# 添加测试科普文章
knowledge_articles.append({
    'id': knowledge_id_counter,
    'title': '如何正确照顾狗狗',
    'content': '狗狗是人类的好朋友，需要我们的细心照顾。首先，要给狗狗提供足够的食物和水。其次，要定期带狗狗去看兽医，进行体检和接种疫苗。此外，还需要每天带狗狗出去散步，让它有足够的运动量。最后，要给狗狗提供一个温暖舒适的家。',
    'author': '宠物专家',
    'created_at': '2023-10-01T00:00:00Z'
})
knowledge_articles.append({
    'id': knowledge_id_counter + 1,
    'title': '猫咪的饮食注意事项',
    'content': '猫咪是一种挑剔的动物，对饮食有很多要求。首先，要给猫咪提供高质量的猫粮，确保营养均衡。其次，要给猫咪提供新鲜的水，每天更换。此外，要注意不要给猫咪喂食人类的食物，尤其是巧克力、洋葱、大蒜等对猫咪有毒的食物。最后，要定期给猫咪清洁食盆和水盆。',
    'author': '宠物医生',
    'created_at': '2023-10-02T00:00:00Z'
})
knowledge_id_counter += 2

pets.append({
    'id': pet_id_counter,
    'name': '小白',
    'type': 'Dog',
    'age': 2,
    'breed': '拉布拉多',
    'description': '性格温顺，喜欢和人玩耍',
    'status': 'available',
    'created_at': '2023-10-01T00:00:00Z'
})
pets.append({
    'id': pet_id_counter + 1,
    'name': '小花',
    'type': 'Cat',
    'age': 1,
    'breed': '波斯猫',
    'description': '毛发柔软，很亲人',
    'status': 'available',
    'created_at': '2023-10-02T00:00:00Z'
})
pets.append({
    'id': pet_id_counter + 2,
    'name': '小黑',
    'type': 'Dog',
    'age': 3,
    'breed': '德国牧羊犬',
    'description': '聪明，训练有素',
    'status': 'available',
    'created_at': '2023-10-03T00:00:00Z'
})
pet_id_counter += 3

# 配置静态文件服务
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory('uploads', filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)