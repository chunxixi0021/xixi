from flask import Flask, request, jsonify, send_from_directory
from flask_restx import Api, Resource, fields
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_login import LoginManager, login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
import uuid
from models import db, User, Pet, PetCategory, PetBreed, PetFavorite, AdoptionApplication, KnowledgeArticle, DatabaseUtils
from functools import wraps
import re

app = Flask(__name__)

# 配置
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 上传配置
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 创建上传目录
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 初始化扩展
CORS(app, resources={r"/api/*": {"origins": "*"}})
jwt = JWTManager(app)
login_manager = LoginManager(app)

# 初始化数据库
DatabaseUtils.init_db(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 初始化API
api = Api(
    app,
    version='2.0',
    title='宠物领养平台API',
    description='宠物领养平台的完整后端API接口文档 - 数据库版',
    doc='/swagger/',
    prefix='/api'
)

# 定义命名空间
ns_user = api.namespace('user', description='用户相关操作')
ns_pet = api.namespace('pet', description='宠物相关操作')
ns_collection = api.namespace('pet/collect', description='收藏相关操作')
ns_apply = api.namespace('apply', description='领养申请相关操作')
ns_knowledge = api.namespace('knowledge', description='宠物科普相关操作')
ns_category = api.namespace('category', description='分类相关操作')

# 数据模型定义
user_model = api.model('User', {
    'id': fields.Integer(readonly=True, description='用户ID'),
    'email': fields.String(required=True, description='用户邮箱'),
    'username': fields.String(required=True, description='用户名'),
    'phone': fields.String(description='联系电话'),
    'address': fields.String(description='地址'),
    'avatar_url': fields.String(description='头像URL'),
    'status': fields.String(description='用户状态'),
    'created_at': fields.String(readonly=True, description='创建时间')
})

login_model = api.model('Login', {
    'email': fields.String(required=True, description='用户邮箱'),
    'password': fields.String(required=True, description='密码')
})

pet_model = api.model('Pet', {
    'id': fields.Integer(readonly=True, description='宠物ID'),
    'name': fields.String(required=True, description='宠物名称'),
    'category_id': fields.Integer(required=True, description='宠物分类ID'),
    'breed_id': fields.Integer(description='宠物品种ID'),
    'age': fields.Integer(required=True, description='宠物年龄'),
    'age_unit': fields.String(description='年龄单位'),
    'gender': fields.String(description='性别'),
    'color': fields.String(description='毛色'),
    'size': fields.String(description='体型'),
    'weight': fields.Float(description='体重'),
    'description': fields.String(required=True, description='宠物描述'),
    'personality': fields.String(description='性格特点'),
    'health_status': fields.String(description='健康状况'),
    'vaccination_status': fields.String(description='疫苗状态'),
    'sterilization_status': fields.String(description='绝育状态'),
    'location_city': fields.String(description='所在城市'),
    'location_district': fields.String(description='所在区县'),
    'contact_person': fields.String(description='联系人'),
    'contact_phone': fields.String(description='联系电话'),
    'contact_wechat': fields.String(description='微信号'),
    'main_image_url': fields.String(description='主图URL'),
    'image_urls': fields.List(fields.String, description='其他图片URLs'),
    'video_urls': fields.List(fields.String, description='视频URLs'),
    'status': fields.String(description='宠物状态'),
    'adoption_fee': fields.Float(description='领养费用'),
    'owner_id': fields.Integer(description='发布者ID'),
    'view_count': fields.Integer(description='浏览次数'),
    'favorite_count': fields.Integer(description='收藏次数'),
    'created_at': fields.String(readonly=True, description='创建时间')
})

collection_model = api.model('Collection', {
    'user_id': fields.Integer(required=True, description='用户ID'),
    'pet_id': fields.Integer(required=True, description='宠物ID')
})

apply_model = api.model('Apply', {
    'id': fields.Integer(readonly=True, description='申请ID'),
    'pet_id': fields.Integer(required=True, description='宠物ID'),
    'applicant_name': fields.String(required=True, description='申请人姓名'),
    'applicant_phone': fields.String(required=True, description='申请人电话'),
    'applicant_address': fields.String(required=True, description='申请人地址'),
    'application_reason': fields.String(required=True, description='申请理由'),
    'pet_experience': fields.String(description='养宠经验'),
    'housing_type': fields.String(description='住房类型'),
    'has_yard': fields.Boolean(description='是否有院子'),
    'has_other_pets': fields.Boolean(description='是否有其他宠物'),
    'other_pets_info': fields.String(description='其他宠物信息'),
    'family_agreement': fields.Boolean(description='家人是否同意'),
    'status': fields.String(description='申请状态'),
    'created_at': fields.String(readonly=True, description='申请时间')
})

knowledge_model = api.model('Knowledge', {
    'id': fields.Integer(readonly=True, description='文章ID'),
    'title': fields.String(required=True, description='文章标题'),
    'content': fields.String(required=True, description='文章内容'),
    'author_name': fields.String(required=True, description='作者名称'),
    'category': fields.String(description='文章分类'),
    'tags': fields.List(fields.String, description='标签'),
    'cover_image_url': fields.String(description='封面图片'),
    'view_count': fields.Integer(description='阅读次数'),
    'like_count': fields.Integer(description='点赞次数'),
    'status': fields.String(description='文章状态'),
    'is_featured': fields.Boolean(description='是否推荐'),
    'created_at': fields.String(readonly=True, description='发布时间')
})

category_model = api.model('Category', {
    'id': fields.Integer(readonly=True, description='分类ID'),
    'name': fields.String(required=True, description='分类名称'),
    'description': fields.String(description='分类描述'),
    'icon_url': fields.String(description='分类图标'),
    'sort_order': fields.Integer(description='排序权重'),
    'status': fields.String(description='状态'),
    'created_at': fields.String(readonly=True, description='创建时间')
})

# 工具函数
def allowed_file(filename):
    """检查文件类型是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_filename(filename):
    """生成唯一文件名"""
    ext = filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    return unique_name

def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """验证手机号格式"""
    pattern = r'^1[3-9]\d{9}$'
    return re.match(pattern, phone) is not None

# JWT装饰器增强版
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # 从请求头获取token
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # 去掉Bearer前缀
            except IndexError:
                return {'message': 'Token格式错误'}, 401
        
        if not token:
            return {'message': 'Token缺失'}, 401
        
        try:
            # 解码token
            data = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
            current_user_email = data['email']
            current_user = User.query.filter_by(email=current_user_email).first()
            
            if not current_user:
                return {'message': '用户不存在'}, 401
                
            if current_user.status != 'active':
                return {'message': '用户账户已被禁用'}, 401
                
        except jwt.ExpiredSignatureError:
            return {'message': 'Token已过期'}, 401
        except jwt.InvalidTokenError:
            return {'message': 'Token无效'}, 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# API路由实现

@ns_user.route('/register')
class UserRegisterResource(Resource):
    @api.expect(api.model('Register', {
        'email': fields.String(required=True, description='用户邮箱'),
        'username': fields.String(required=True, description='用户名'),
        'password': fields.String(required=True, description='密码'),
        'phone': fields.String(description='联系电话'),
        'address': fields.String(description='地址')
    }))
    @api.response(201, '注册成功')
    @api.response(400, '参数错误')
    @api.response(409, '邮箱已存在')
    def post(self):
        """用户注册"""
        data = request.get_json()
        
        # 验证必填字段
        if not data or not data.get('email') or not data.get('password') or not data.get('username'):
            return {'message': '邮箱、密码和用户名不能为空'}, 400
        
        email = data.get('email').strip().lower()
        username = data.get('username').strip()
        password = data.get('password')
        phone = data.get('phone', '').strip()
        address = data.get('address', '').strip()
        
        # 验证邮箱格式
        if not validate_email(email):
            return {'message': '邮箱格式不正确'}, 400
        
        # 验证密码强度
        if len(password) < 6:
            return {'message': '密码长度至少6位'}, 400
        
        # 验证手机号
        if phone and not validate_phone(phone):
            return {'message': '手机号格式不正确'}, 400
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return {'message': '邮箱已被注册'}, 409
        
        # 创建新用户
        hashed_password = generate_password_hash(password)
        user = User(
            email=email,
            username=username,
            password=hashed_password,
            phone=phone if phone else None,
            address=address if address else None
        )
        
        try:
            db.session.add(user)
            db.session.commit()
            
            return {
                'message': '注册成功',
                'user': user.to_dict(include_email=True)
            }, 201
            
        except Exception as e:
            db.session.rollback()
            return {'message': f'注册失败: {str(e)}'}, 500

@ns_user.route('/login')
class UserLoginResource(Resource):
    @api.expect(login_model)
    @api.response(200, '登录成功')
    @api.response(400, '参数错误')
    @api.response(401, '认证失败')
    def post(self):
        """用户登录"""
        data = request.get_json()
        
        # 验证输入
        if not data or not data.get('email') or not data.get('password'):
            return {'message': '邮箱和密码不能为空'}, 400
        
        email = data.get('email').strip().lower()
        password = data.get('password')
        
        # 查找用户
        user = User.query.filter_by(email=email).first()
        if not user:
            return {'message': '邮箱或密码错误'}, 401
        
        # 验证密码
        if not check_password_hash(user.password, password):
            return {'message': '邮箱或密码错误'}, 401
        
        # 检查用户状态
        if user.status != 'active':
            return {'message': '用户账户已被禁用'}, 401
        
        # 生成JWT token
        access_token = create_access_token(identity={'email': user.email})
        
        # 记录登录（可选）
        # login_user(user)
        
        return {
            'message': '登录成功',
            'token': access_token,
            'user': user.to_dict(include_email=True)
        }, 200

@ns_user.route('/profile')
class UserProfileResource(Resource):
    @token_required
    @api.response(200, '获取用户信息成功', user_model)
    @api.response(401, '未授权')
    def get(self, current_user):
        """获取当前用户信息"""
        return current_user.to_dict(include_email=True), 200
    
    @token_required
    @api.expect(api.model('UpdateProfile', {
        'username': fields.String(description='用户名'),
        'phone': fields.String(description='联系电话'),
        'address': fields.String(description='地址'),
        'avatar_url': fields.String(description='头像URL')
    }))
    @api.response(200, '更新用户信息成功', user_model)
    @api.response(400, '参数错误')
    def put(self, current_user):
        """更新用户信息"""
        data = request.get_json()
        
        if not data:
            return {'message': '没有提供更新数据'}, 400
        
        # 更新用户信息
        if 'username' in data:
            current_user.username = data['username'].strip()
        if 'phone' in data:
            phone = data['phone'].strip()
            if phone and not validate_phone(phone):
                return {'message': '手机号格式不正确'}, 400
            current_user.phone = phone if phone else None
        if 'address' in data:
            current_user.address = data['address'].strip() if data['address'] else None
        if 'avatar_url' in data:
            current_user.avatar_url = data['avatar_url'].strip() if data['avatar_url'] else None
        
        try:
            db.session.commit()
            return current_user.to_dict(include_email=True), 200
        except Exception as e:
            db.session.rollback()
            return {'message': f'更新失败: {str(e)}'}, 500

@ns_pet.route('/pets')
class PetListResource(Resource):
    @api.response(200, '获取宠物列表成功', [pet_model])
    @api.doc(params={
        'page': '页码（默认1）',
        'per_page': '每页数量（默认20）',
        'category_id': '分类ID',
        'status': '宠物状态',
        'city': '城市',
        'gender': '性别',
        'age_min': '最小年龄',
        'age_max': '最大年龄',
        'sort': '排序方式（created_at, view_count, favorite_count）',
        'order': '排序顺序（asc, desc）'
    })
    def get(self):
        """获取宠物列表（支持分页和筛选）"""
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        category_id = request.args.get('category_id', type=int)
        status = request.args.get('status')
        city = request.args.get('city')
        gender = request.args.get('gender')
        age_min = request.args.get('age_min', type=int)
        age_max = request.args.get('age_max', type=int)
        sort = request.args.get('sort', 'created_at')
        order = request.args.get('order', 'desc')
        
        # 基础查询
        query = Pet.query
        
        # 应用筛选条件
        if category_id:
            query = query.filter_by(category_id=category_id)
        if status:
            query = query.filter_by(status=status)
        if city:
            query = query.filter(Pet.location_city.contains(city))
        if gender:
            query = query.filter_by(gender=gender)
        if age_min is not None:
            query = query.filter(Pet.age >= age_min)
        if age_max is not None:
            query = query.filter(Pet.age <= age_max)
        
        # 排序
        if sort in ['created_at', 'view_count', 'favorite_count']:
            sort_field = getattr(Pet, sort)
            if order == 'desc':
                query = query.order_by(sort_field.desc())
            else:
                query = query.order_by(sort_field.asc())
        
        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        pets = pagination.items
        
        return {
            'pets': [pet.to_dict(include_owner=True) for pet in pets],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }, 200
    
    @token_required
    @api.expect(pet_model)
    @api.response(201, '发布宠物成功', pet_model)
    @api.response(400, '参数错误')
    def post(self, current_user):
        """发布宠物"""
        data = request.get_json()
        
        if not data:
            return {'message': '没有提供数据'}, 400
        
        # 验证必填字段
        required_fields = ['name', 'category_id', 'age', 'description']
        for field in required_fields:
            if not data.get(field):
                return {'message': f'{field}不能为空'}, 400
        
        # 验证分类是否存在
        category = PetCategory.query.get(data['category_id'])
        if not category:
            return {'message': '宠物分类不存在'}, 400
        
        # 验证品种是否存在（如果提供了）
        breed_id = data.get('breed_id')
        if breed_id:
            breed = PetBreed.query.get(breed_id)
            if not breed:
                return {'message': '宠物品种不存在'}, 400
            if breed.category_id != data['category_id']:
                return {'message': '品种与分类不匹配'}, 400
        
        # 创建宠物
        pet = Pet(
            name=data['name'].strip(),
            category_id=data['category_id'],
            breed_id=breed_id,
            age=data['age'],
            age_unit=data.get('age_unit', 'years'),
            gender=data.get('gender', 'unknown'),
            color=data.get('color', '').strip() if data.get('color') else None,
            size=data.get('size', 'medium'),
            weight=data.get('weight'),
            description=data['description'].strip(),
            personality=data.get('personality', '').strip() if data.get('personality') else None,
            health_status=data.get('health_status', '').strip() if data.get('health_status') else None,
            vaccination_status=data.get('vaccination_status', 'unknown'),
            sterilization_status=data.get('sterilization_status', 'unknown'),
            location_city=data.get('location_city', '').strip() if data.get('location_city') else None,
            location_district=data.get('location_district', '').strip() if data.get('location_district') else None,
            contact_person=data.get('contact_person', '').strip() if data.get('contact_person') else None,
            contact_phone=data.get('contact_phone', '').strip() if data.get('contact_phone') else None,
            contact_wechat=data.get('contact_wechat', '').strip() if data.get('contact_wechat') else None,
            main_image_url=data.get('main_image_url', '').strip() if data.get('main_image_url') else None,
            image_urls=data.get('image_urls', []),
            video_urls=data.get('video_urls', []),
            adoption_fee=data.get('adoption_fee'),
            owner_id=current_user.id,
            published_at=datetime.utcnow() if data.get('status') == 'available' else None
        )
        
        try:
            db.session.add(pet)
            db.session.commit()
            
            return pet.to_dict(include_owner=True), 201
            
        except Exception as e:
            db.session.rollback()
            return {'message': f'发布失败: {str(e)}'}, 500

@ns_pet.route('/<int:pet_id>')
class PetResource(Resource):
    @api.response(200, '获取宠物详情成功', pet_model)
    @api.response(404, '宠物不存在')
    def get(self, pet_id):
        """获取宠物详情"""
        pet = Pet.query.get(pet_id)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 增加浏览次数
        pet.view_count += 1
        db.session.commit()
        
        return pet.to_dict(include_owner=True), 200
    
    @token_required
    @api.expect(pet_model)
    @api.response(200, '更新宠物信息成功', pet_model)
    @api.response(404, '宠物不存在')
    @api.response(403, '没有权限')
    def put(self, current_user, pet_id):
        """更新宠物信息或下架宠物"""
        pet = Pet.query.get(pet_id)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 检查权限（只有发布者或管理员可以更新）
        if pet.owner_id != current_user.id:
            return {'message': '没有权限更新此宠物信息'}, 403
        
        data = request.get_json()
        if not data:
            return {'message': '没有提供更新数据'}, 400
        
        # 更新宠物信息
        if 'name' in data:
            pet.name = data['name'].strip()
        if 'category_id' in data:
            # 验证分类
            category = PetCategory.query.get(data['category_id'])
            if not category:
                return {'message': '宠物分类不存在'}, 400
            pet.category_id = data['category_id']
        if 'breed_id' in data:
            if data['breed_id']:
                breed = PetBreed.query.get(data['breed_id'])
                if not breed:
                    return {'message': '宠物品种不存在'}, 400
                pet.breed_id = data['breed_id']
            else:
                pet.breed_id = None
        if 'age' in data:
            pet.age = data['age']
        if 'age_unit' in data:
            pet.age_unit = data['age_unit']
        if 'gender' in data:
            pet.gender = data['gender']
        if 'color' in data:
            pet.color = data['color'].strip() if data['color'] else None
        if 'size' in data:
            pet.size = data['size']
        if 'weight' in data:
            pet.weight = data['weight']
        if 'description' in data:
            pet.description = data['description'].strip()
        if 'personality' in data:
            pet.personality = data['personality'].strip() if data['personality'] else None
        if 'health_status' in data:
            pet.health_status = data['health_status'].strip() if data['health_status'] else None
        if 'vaccination_status' in data:
            pet.vaccination_status = data['vaccination_status']
        if 'sterilization_status' in data:
            pet.sterilization_status = data['sterilization_status']
        if 'location_city' in data:
            pet.location_city = data['location_city'].strip() if data['location_city'] else None
        if 'location_district' in data:
            pet.location_district = data['location_district'].strip() if data['location_district'] else None
        if 'contact_person' in data:
            pet.contact_person = data['contact_person'].strip() if data['contact_person'] else None
        if 'contact_phone' in data:
            pet.contact_phone = data['contact_phone'].strip() if data['contact_phone'] else None
        if 'contact_wechat' in data:
            pet.contact_wechat = data['contact_wechat'].strip() if data['contact_wechat'] else None
        if 'main_image_url' in data:
            pet.main_image_url = data['main_image_url'].strip() if data['main_image_url'] else None
        if 'image_urls' in data:
            pet.image_urls = data['image_urls']
        if 'video_urls' in data:
            pet.video_urls = data['video_urls']
        if 'adoption_fee' in data:
            pet.adoption_fee = data['adoption_fee']
        if 'status' in data and data['status'] in ['available', 'reserved', 'adopted', 'off_shelf']:
            pet.status = data['status']
            if data['status'] == 'available' and not pet.published_at:
                pet.published_at = datetime.utcnow()
        
        try:
            db.session.commit()
            return pet.to_dict(include_owner=True), 200
        except Exception as e:
            db.session.rollback()
            return {'message': f'更新失败: {str(e)}'}, 500
    
    @token_required
    @api.response(200, '删除宠物成功')
    @api.response(404, '宠物不存在')
    @api.response(403, '没有权限')
    def delete(self, current_user, pet_id):
        """删除宠物信息"""
        pet = Pet.query.get(pet_id)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 检查权限
        if pet.owner_id != current_user.id:
            return {'message': '没有权限删除此宠物'}, 403
        
        try:
            db.session.delete(pet)
            db.session.commit()
            return {'message': '宠物已删除'}, 200
        except Exception as e:
            db.session.rollback()
            return {'message': f'删除失败: {str(e)}'}, 500

@ns_collection.route('/<int:pet_id>')
class PetCollectionResource(Resource):
    @token_required
    @api.expect(collection_model)
    @api.response(200, '收藏/取消收藏成功')
    @api.response(400, '参数错误')
    @api.response(404, '宠物不存在')
    def put(self, current_user, pet_id):
        """收藏/取消收藏宠物"""
        data = request.get_json()
        
        if not data or 'user_id' not in data:
            return {'message': '用户ID不能为空'}, 400
        
        user_id = data['user_id']
        
        # 验证用户ID是否匹配当前用户
        if user_id != current_user.id:
            return {'message': '只能操作自己的收藏'}, 400
        
        # 检查宠物是否存在
        pet = Pet.query.get(pet_id)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 检查是否已经收藏
        favorite = PetFavorite.query.filter_by(user_id=user_id, pet_id=pet_id).first()
        
        if favorite:
            # 取消收藏
            try:
                db.session.delete(favorite)
                db.session.commit()
                return {'message': '已取消收藏', 'is_favorited': False}, 200
            except Exception as e:
                db.session.rollback()
                return {'message': f'取消收藏失败: {str(e)}'}, 500
        else:
            # 添加收藏
            favorite = PetFavorite(user_id=user_id, pet_id=pet_id)
            try:
                db.session.add(favorite)
                db.session.commit()
                return {'message': '已收藏', 'is_favorited': True}, 200
            except Exception as e:
                db.session.rollback()
                return {'message': f'收藏失败: {str(e)}'}, 500

@ns_collection.route('/user/<int:user_id>')
class UserCollectionListResource(Resource):
    @api.response(200, '获取用户收藏列表成功', [pet_model])
    @api.doc(params={
        'page': '页码（默认1）',
        'per_page': '每页数量（默认20）'
    })
    def get(self, user_id):
        """获取用户收藏的宠物列表"""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # 获取用户的收藏
        query = Pet.query.join(PetFavorite).filter(PetFavorite.user_id == user_id)
        
        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        pets = pagination.items
        
        return {
            'pets': [pet.to_dict(include_owner=True) for pet in pets],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }, 200

@ns_apply.route('/')
class ApplyResource(Resource):
    @token_required
    @api.expect(apply_model)
    @api.response(201, '提交领养申请成功', apply_model)
    @api.response(400, '参数错误')
    @api.response(404, '宠物不存在')
    def post(self, current_user):
        """提交领养申请"""
        data = request.get_json()
        
        if not data:
            return {'message': '没有提供数据'}, 400
        
        # 验证必填字段
        required_fields = ['pet_id', 'applicant_name', 'applicant_phone', 'applicant_address', 'application_reason']
        for field in required_fields:
            if not data.get(field):
                return {'message': f'{field}不能为空'}, 400
        
        pet_id = data['pet_id']
        
        # 检查宠物是否存在
        pet = Pet.query.get(pet_id)
        if not pet:
            return {'message': '宠物不存在'}, 404
        
        # 检查宠物是否可领养
        if pet.status != 'available':
            return {'message': '该宠物当前不可领养'}, 400
        
        # 检查是否已经申请过
        existing_application = AdoptionApplication.query.filter_by(
            pet_id=pet_id, 
            applicant_id=current_user.id,
            status='pending'
        ).first()
        
        if existing_application:
            return {'message': '您已经申请过该宠物，请等待审核结果'}, 400
        
        # 创建领养申请
        application = AdoptionApplication(
            pet_id=pet_id,
            applicant_id=current_user.id,
            applicant_name=data['applicant_name'].strip(),
            applicant_phone=data['applicant_phone'].strip(),
            applicant_email=current_user.email,
            applicant_address=data['applicant_address'].strip(),
            applicant_age=data.get('applicant_age'),
            applicant_occupation=data.get('applicant_occupation', '').strip() if data.get('applicant_occupation') else None,
            applicant_income_range=data.get('applicant_income_range', '').strip() if data.get('applicant_income_range') else None,
            application_reason=data['application_reason'].strip(),
            pet_experience=data.get('pet_experience', '').strip() if data.get('pet_experience') else None,
            housing_type=data.get('housing_type'),
            has_yard=data.get('has_yard', False),
            has_other_pets=data.get('has_other_pets', False),
            other_pets_info=data.get('other_pets_info', '').strip() if data.get('other_pets_info') else None,
            family_agreement=data.get('family_agreement', False)
        )
        
        try:
            db.session.add(application)
            db.session.commit()
            
            return application.to_dict(include_pet=True), 201
            
        except Exception as e:
            db.session.rollback()
            return {'message': f'提交申请失败: {str(e)}'}, 500

@ns_apply.route('/user/<int:user_id>')
class UserApplicationListResource(Resource):
    @api.response(200, '获取用户申请列表成功', [apply_model])
    @api.doc(params={
        'page': '页码（默认1）',
        'per_page': '每页数量（默认20）',
        'status': '申请状态'
    })
    def get(self, user_id):
        """获取用户的领养申请列表"""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        
        # 基础查询
        query = AdoptionApplication.query.filter_by(applicant_id=user_id)
        
        # 状态筛选
        if status:
            query = query.filter_by(status=status)
        
        # 排序（按创建时间倒序）
        query = query.order_by(AdoptionApplication.created_at.desc())
        
        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        applications = pagination.items
        
        return {
            'applications': [app.to_dict(include_pet=True) for app in applications],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }, 200

@ns_apply.route('/<int:application_id>')
class ApplicationDetailResource(Resource):
    @token_required
    @api.response(200, '获取申请详情成功', apply_model)
    @api.response(404, '申请不存在')
    @api.response(403, '没有权限')
    def get(self, current_user, application_id):
        """获取申请详情"""
        application = AdoptionApplication.query.get(application_id)
        if not application:
            return {'message': '申请不存在'}, 404
        
        # 检查权限（申请人或宠物发布者可以查看）
        if application.applicant_id != current_user.id and application.pet.owner_id != current_user.id:
            return {'message': '没有权限查看此申请'}, 403
        
        return application.to_dict(include_pet=True, include_applicant=True), 200

@ns_knowledge.route('/')
class KnowledgeListResource(Resource):
    @api.response(200, '获取科普文章列表成功', [knowledge_model])
    @api.doc(params={
        'page': '页码（默认1）',
        'per_page': '每页数量（默认20）',
        'category': '文章分类',
        'is_featured': '是否推荐（true/false）',
        'search': '搜索关键词'
    })
    def get(self):
        """获取科普文章列表"""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        category = request.args.get('category')
        is_featured = request.args.get('is_featured')
        search = request.args.get('search')
        
        # 基础查询 - 只显示已发布的文章
        query = KnowledgeArticle.query.filter_by(status='published')
        
        # 筛选条件
        if category:
            query = query.filter_by(category=category)
        if is_featured is not None:
            query = query.filter_by(is_featured=is_featured.lower() == 'true')
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                db.or_(
                    KnowledgeArticle.title.contains(search_term),
                    KnowledgeArticle.content.contains(search_term),
                    KnowledgeArticle.summary.contains(search_term)
                )
            )
        
        # 排序（按发布时间倒序）
        query = query.order_by(KnowledgeArticle.published_at.desc())
        
        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        articles = pagination.items
        
        return {
            'articles': [article.to_dict(include_author=True) for article in articles],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }, 200
    
    @token_required
    @api.expect(knowledge_model)
    @api.response(201, '发布科普文章成功', knowledge_model)
    @api.response(400, '参数错误')
    def post(self, current_user):
        """发布科普文章"""
        data = request.get_json()
        
        if not data:
            return {'message': '没有提供数据'}, 400
        
        # 验证必填字段
        required_fields = ['title', 'content', 'author_name']
        for field in required_fields:
            if not data.get(field):
                return {'message': f'{field}不能为空'}, 400
        
        # 生成slug（URL友好的标识）
        title = data['title'].strip()
        slug = re.sub(r'[^\w\s-]', '', title.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        
        # 确保slug唯一
        original_slug = slug
        counter = 1
        while KnowledgeArticle.query.filter_by(slug=slug).first():
            slug = f"{original_slug}-{counter}"
            counter += 1
        
        # 创建文章
        article = KnowledgeArticle(
            title=title,
            slug=slug,
            content=data['content'].strip(),
            summary=data.get('summary', '').strip() if data.get('summary') else None,
            author_id=current_user.id,
            author_name=data['author_name'].strip(),
            category=data.get('category', '').strip() if data.get('category') else None,
            tags=data.get('tags', []),
            cover_image_url=data.get('cover_image_url', '').strip() if data.get('cover_image_url') else None,
            status=data.get('status', 'draft'),
            published_at=datetime.utcnow() if data.get('status') == 'published' else None,
            is_featured=data.get('is_featured', False),
            meta_title=data.get('meta_title', '').strip() if data.get('meta_title') else None,
            meta_description=data.get('meta_description', '').strip() if data.get('meta_description') else None,
            meta_keywords=data.get('meta_keywords', '').strip() if data.get('meta_keywords') else None
        )
        
        try:
            db.session.add(article)
            db.session.commit()
            
            return article.to_dict(include_author=True), 201
            
        except Exception as e:
            db.session.rollback()
            return {'message': f'发布失败: {str(e)}'}, 500

@ns_knowledge.route('/<int:article_id>')
class KnowledgeDetailResource(Resource):
    @api.response(200, '获取科普文章详情成功', knowledge_model)
    @api.response(404, '文章不存在')
    def get(self, article_id):
        """获取科普文章详情"""
        article = KnowledgeArticle.query.get(article_id)
        if not article:
            return {'message': '科普文章不存在'}, 404
        
        # 增加阅读次数
        article.view_count += 1
        db.session.commit()
        
        return article.to_dict(include_author=True), 200

@ns_category.route('/')
class CategoryListResource(Resource):
    @api.response(200, '获取分类列表成功', [category_model])
    def get(self):
        """获取宠物分类列表"""
        categories = PetCategory.query.filter_by(status='active').order_by(PetCategory.sort_order).all()
        return [category.to_dict() for category in categories], 200

@ns_category.route('/<int:category_id>/breeds')
class CategoryBreedResource(Resource):
    @api.response(200, '获取品种列表成功')
    def get(self, category_id):
        """获取指定分类下的品种列表"""
        # 验证分类是否存在
        category = PetCategory.query.get(category_id)
        if not category:
            return {'message': '分类不存在'}, 404
        
        breeds = PetBreed.query.filter_by(category_id=category_id).all()
        return [breed.to_dict() for breed in breeds], 200

# 文件上传接口
@app.route('/api/upload', methods=['POST'])
@token_required
def upload_file(current_user):
    """文件上传接口"""
    if 'file' not in request.files:
        return {'message': '没有上传文件'}, 400
    
    file = request.files['file']
    if file.filename == '':
        return {'message': '没有选择文件'}, 400
    
    if file and allowed_file(file.filename):
        filename = generate_unique_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            file.save(filepath)
            
            # 生成访问URL
            file_url = f"{request.host_url.rstrip('/')}/uploads/{filename}"
            
            return {
                'message': '文件上传成功',
                'filename': filename,
                'url': file_url
            }, 201
            
        except Exception as e:
            return {'message': f'文件保存失败: {str(e)}'}, 500
    
    return {'message': '文件类型不允许'}, 400

# 静态文件服务
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """提供上传的文件访问"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# 健康检查接口
@app.route('/api/health')
def health_check():
    """健康检查接口"""
    try:
        # 检查数据库连接
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'
    
    return {
        'status': 'healthy' if db_status == 'healthy' else 'unhealthy',
        'database': db_status,
        'timestamp': datetime.utcnow().isoformat()
    }, 200 if db_status == 'healthy' else 503

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return {'message': '接口不存在'}, 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return {'message': '服务器内部错误'}, 500

# JWT错误处理
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return {'message': 'Token已过期'}, 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return {'message': 'Token无效'}, 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return {'message': 'Token缺失'}, 401

if __name__ == '__main__':
    print("🐾 宠物领养平台API服务器启动中...")
    print(f"📖 Swagger文档: http://localhost:5000/swagger/")
    print(f"💾 数据库: MySQL + SQLAlchemy ORM")
    print(f"🔐 JWT认证: 已启用")
    print(f"📁 文件上传: 已启用")
    
    app.run(debug=True, host='0.0.0.0', port=5000)