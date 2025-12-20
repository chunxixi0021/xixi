# 数据库连接配置和ORM模型
# 使用SQLAlchemy作为ORM框架

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json
from sqlalchemy import TypeDecorator, types

# 初始化数据库
db = SQLAlchemy()

class JSONType(TypeDecorator):
    """自定义JSON类型，兼容不同数据库"""
    impl = types.Text
    
    def process_bind_param(self, value, dialect):
        if value is not None:
            return json.dumps(value)
        return value
    
    def process_result_value(self, value, dialect):
        if value is not None:
            return json.loads(value)
        return value

# 用户模型
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(255), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    avatar_url = db.Column(db.String(500))
    status = db.Column(db.Enum('active', 'inactive', 'banned'), default='active', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系定义
    published_pets = db.relationship('Pet', backref='owner', lazy='dynamic', foreign_keys='Pet.owner_id')
    favorite_pets = db.relationship('PetFavorite', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    applications = db.relationship('AdoptionApplication', backref='applicant', lazy='dynamic', foreign_keys='AdoptionApplication.applicant_id')
    reviewed_applications = db.relationship('AdoptionApplication', backref='reviewer', lazy='dynamic', foreign_keys='AdoptionApplication.reviewed_by')
    knowledge_articles = db.relationship('KnowledgeArticle', backref='author', lazy='dynamic')
    notifications = db.relationship('UserNotification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    view_logs = db.relationship('PetViewLog', backref='user', lazy='dynamic')
    
    def to_dict(self, include_email=False):
        """转换为字典格式"""
        data = {
            'id': self.id,
            'username': self.username,
            'phone': self.phone,
            'address': self.address,
            'avatar_url': self.avatar_url,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_email:
            data['email'] = self.email
        return data
    
    def get_id(self):
        """Flask-Login要求的方法"""
        return str(self.id)

# 宠物分类模型
class PetCategory(db.Model):
    __tablename__ = 'pet_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon_url = db.Column(db.String(500))
    sort_order = db.Column(db.Integer, default=0, index=True)
    status = db.Column(db.Enum('active', 'inactive'), default='active', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系定义
    breeds = db.relationship('PetBreed', backref='category', lazy='dynamic', cascade='all, delete-orphan')
    pets = db.relationship('Pet', backref='category', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon_url': self.icon_url,
            'sort_order': self.sort_order,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# 宠物品种模型
class PetBreed(db.Model):
    __tablename__ = 'pet_breeds'
    
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('pet_categories.id'), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text)
    characteristics = db.Column(db.Text)
    care_requirements = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系定义
    pets = db.relationship('Pet', backref='breed', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'category_id': self.category_id,
            'name': self.name,
            'description': self.description,
            'characteristics': self.characteristics,
            'care_requirements': self.care_requirements,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# 宠物模型
class Pet(db.Model):
    __tablename__ = 'pets'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('pet_categories.id'), nullable=False, index=True)
    breed_id = db.Column(db.Integer, db.ForeignKey('pet_breeds.id'), index=True)
    age = db.Column(db.Integer, nullable=False)
    age_unit = db.Column(db.Enum('months', 'years'), default='years')
    gender = db.Column(db.Enum('male', 'female', 'unknown'), default='unknown', index=True)
    color = db.Column(db.String(100))
    size = db.Column(db.Enum('small', 'medium', 'large'), default='medium')
    weight = db.Column(db.Numeric(5, 2))
    description = db.Column(db.Text, nullable=False)
    personality = db.Column(db.Text)
    health_status = db.Column(db.Text)
    vaccination_status = db.Column(db.Enum('complete', 'partial', 'none', 'unknown'), default='unknown')
    sterilization_status = db.Column(db.Enum('yes', 'no', 'unknown'), default='unknown')
    
    # 位置和联系信息
    location_city = db.Column(db.String(100), index=True)
    location_district = db.Column(db.String(100))
    contact_person = db.Column(db.String(255))
    contact_phone = db.Column(db.String(20))
    contact_wechat = db.Column(db.String(100))
    
    # 图片和媒体
    main_image_url = db.Column(db.String(500))
    image_urls = db.Column(JSONType)
    video_urls = db.Column(JSONType)
    
    # 状态和元数据
    status = db.Column(db.Enum('available', 'reserved', 'adopted', 'off_shelf'), default='available', index=True)
    adoption_fee = db.Column(db.Numeric(10, 2))
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    view_count = db.Column(db.Integer, default=0)
    favorite_count = db.Column(db.Integer, default=0)
    
    # 时间戳
    published_at = db.Column(db.DateTime, index=True)
    adopted_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系定义
    applications = db.relationship('AdoptionApplication', backref='pet', lazy='dynamic', cascade='all, delete-orphan')
    favorites = db.relationship('PetFavorite', backref='pet', lazy='dynamic', cascade='all, delete-orphan')
    view_logs = db.relationship('PetViewLog', backref='pet', lazy='dynamic')
    
    def to_dict(self, include_owner=False):
        """转换为字典格式"""
        data = {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,
            'breed_id': self.breed_id,
            'age': self.age,
            'age_unit': self.age_unit,
            'gender': self.gender,
            'color': self.color,
            'size': self.size,
            'weight': float(self.weight) if self.weight else None,
            'description': self.description,
            'personality': self.personality,
            'health_status': self.health_status,
            'vaccination_status': self.vaccination_status,
            'sterilization_status': self.sterilization_status,
            'location_city': self.location_city,
            'location_district': self.location_district,
            'contact_person': self.contact_person,
            'contact_phone': self.contact_phone,
            'contact_wechat': self.contact_wechat,
            'main_image_url': self.main_image_url,
            'image_urls': self.image_urls or [],
            'video_urls': self.video_urls or [],
            'status': self.status,
            'adoption_fee': float(self.adoption_fee) if self.adoption_fee else None,
            'owner_id': self.owner_id,
            'view_count': self.view_count,
            'favorite_count': self.favorite_count,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'adopted_at': self.adopted_at.isoformat() if self.adopted_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # 包含关联对象数据
        if self.category:
            data['category'] = self.category.to_dict()
        if self.breed:
            data['breed'] = self.breed.to_dict()
        if include_owner and self.owner:
            data['owner'] = self.owner.to_dict()
            
        return data

# 宠物收藏模型
class PetFavorite(db.Model):
    __tablename__ = 'pet_favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 复合唯一索引
    __table_args__ = (
        db.UniqueConstraint('user_id', 'pet_id', name='uk_user_pet'),
        db.Index('idx_user_id', 'user_id'),
        db.Index('idx_pet_id', 'pet_id'),
        db.Index('idx_created_at', 'created_at')
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'pet_id': self.pet_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'pet': self.pet.to_dict() if self.pet else None
        }

# 领养申请模型
class AdoptionApplication(db.Model):
    __tablename__ = 'adoption_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False, index=True)
    applicant_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # 申请人信息（冗余存储）
    applicant_name = db.Column(db.String(255), nullable=False)
    applicant_phone = db.Column(db.String(20), nullable=False)
    applicant_email = db.Column(db.String(255), nullable=False)
    applicant_address = db.Column(db.Text, nullable=False)
    applicant_age = db.Column(db.Integer)
    applicant_occupation = db.Column(db.String(255))
    applicant_income_range = db.Column(db.String(100))
    
    # 申请信息
    application_reason = db.Column(db.Text, nullable=False)
    pet_experience = db.Column(db.Text)
    housing_type = db.Column(db.Enum('apartment', 'house', 'villa', 'other'))
    has_yard = db.Column(db.Boolean, default=False)
    has_other_pets = db.Column(db.Boolean, default=False)
    other_pets_info = db.Column(db.Text)
    family_agreement = db.Column(db.Boolean, default=False)
    
    # 申请状态
    status = db.Column(db.Enum('pending', 'reviewing', 'approved', 'rejected', 'cancelled', 'completed'), 
                      default='pending', index=True)
    
    # 审核信息
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    reviewed_at = db.Column(db.DateTime, index=True)
    review_notes = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_pet=False, include_applicant=False):
        """转换为字典格式"""
        data = {
            'id': self.id,
            'pet_id': self.pet_id,
            'applicant_id': self.applicant_id,
            'applicant_name': self.applicant_name,
            'applicant_phone': self.applicant_phone,
            'applicant_email': self.applicant_email,
            'applicant_address': self.applicant_address,
            'applicant_age': self.applicant_age,
            'applicant_occupation': self.applicant_occupation,
            'applicant_income_range': self.applicant_income_range,
            'application_reason': self.application_reason,
            'pet_experience': self.pet_experience,
            'housing_type': self.housing_type,
            'has_yard': self.has_yard,
            'has_other_pets': self.has_other_pets,
            'other_pets_info': self.other_pets_info,
            'family_agreement': self.family_agreement,
            'status': self.status,
            'reviewed_by': self.reviewed_by,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'review_notes': self.review_notes,
            'rejection_reason': self.rejection_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # 包含关联对象数据
        if include_pet and self.pet:
            data['pet'] = self.pet.to_dict()
        if include_applicant and self.applicant:
            data['applicant'] = self.applicant.to_dict()
        if self.reviewer:
            data['reviewer'] = self.reviewer.to_dict()
            
        return data

# 科普文章模型
class KnowledgeArticle(db.Model):
    __tablename__ = 'knowledge_articles'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    author_name = db.Column(db.String(255), nullable=False)
    
    # 文章元数据
    category = db.Column(db.String(100), index=True)
    tags = db.Column(JSONType)
    cover_image_url = db.Column(db.String(500))
    
    # 阅读统计
    view_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    share_count = db.Column(db.Integer, default=0)
    
    # 文章状态
    status = db.Column(db.Enum('draft', 'published', 'archived'), default='draft', index=True)
    published_at = db.Column(db.DateTime, index=True)
    is_featured = db.Column(db.Boolean, default=False, index=True)
    
    # SEO优化
    meta_title = db.Column(db.String(255))
    meta_description = db.Column(db.Text)
    meta_keywords = db.Column(db.String(500))
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_author=False):
        """转换为字典格式"""
        data = {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'content': self.content,
            'summary': self.summary,
            'author_id': self.author_id,
            'author_name': self.author_name,
            'category': self.category,
            'tags': self.tags or [],
            'cover_image_url': self.cover_image_url,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'share_count': self.share_count,
            'status': self.status,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'is_featured': self.is_featured,
            'meta_title': self.meta_title,
            'meta_description': self.meta_description,
            'meta_keywords': self.meta_keywords,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # 包含关联对象数据
        if include_author and self.author:
            data['author'] = self.author.to_dict()
            
        return data

# 用户通知模型
class UserNotification(db.Model):
    __tablename__ = 'user_notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    type = db.Column(db.Enum('system', 'application_update', 'pet_status', 'article_comment', 'favorite_update'), 
                     nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    
    # 关联数据
    related_pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), index=True)
    related_application_id = db.Column(db.Integer, db.ForeignKey('adoption_applications.id'), index=True)
    related_article_id = db.Column(db.Integer, db.ForeignKey('knowledge_articles.id'), index=True)
    
    # 状态
    is_read = db.Column(db.Boolean, default=False, index=True)
    read_at = db.Column(db.DateTime)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'title': self.title,
            'content': self.content,
            'related_pet_id': self.related_pet_id,
            'related_application_id': self.related_application_id,
            'related_article_id': self.related_article_id,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'related_pet': self.related_pet.to_dict() if self.related_pet else None,
            'related_application': self.related_application.to_dict() if self.related_application else None,
            'related_article': self.related_article.to_dict() if self.related_article else None
        }

# 宠物浏览记录模型
class PetViewLog(db.Model):
    __tablename__ = 'pet_view_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    ip_address = db.Column(db.String(45), index=True)
    user_agent = db.Column(db.Text)
    view_duration = db.Column(db.Integer)  # 浏览时长（秒）
    referrer = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'pet_id': self.pet_id,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'view_duration': self.view_duration,
            'referrer': self.referrer,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# 系统配置模型
class SystemSetting(db.Model):
    __tablename__ = 'system_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(255), unique=True, nullable=False, index=True)
    setting_value = db.Column(db.Text)
    description = db.Column(db.Text)
    setting_type = db.Column(db.Enum('string', 'number', 'boolean', 'json'), default='string')
    is_public = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_typed_value(self):
        """根据类型返回转换后的值"""
        if self.setting_value is None:
            return None
            
        try:
            if self.setting_type == 'boolean':
                return self.setting_value.lower() in ('true', '1', 'yes', 'on')
            elif self.setting_type == 'number':
                return float(self.setting_value)
            elif self.setting_type == 'json':
                return json.loads(self.setting_value)
            else:
                return self.setting_value
        except (ValueError, json.JSONDecodeError):
            return self.setting_value
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'typed_value': self.get_typed_value(),
            'description': self.description,
            'setting_type': self.setting_type,
            'is_public': self.is_public,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# 数据库工具函数
class DatabaseUtils:
    """数据库工具类"""
    
    @staticmethod
    def init_db(app):
        """初始化数据库"""
        # 配置数据库连接
        app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@127.0.0.1:3305/pet_adoption_platform'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_size': 10,
            'pool_recycle': 3600,
            'pool_pre_ping': True
        }
        
        # 初始化数据库
        db.init_app(app)
        
        # 创建所有表
        with app.app_context():
            db.create_all()
            
            # 插入默认数据
            DatabaseUtils.insert_default_data()
    
    @staticmethod
    def insert_default_data():
        """插入默认数据"""
        try:
            # 检查是否已有数据
            if PetCategory.query.count() == 0:
                # 插入默认宠物分类
                categories = [
                    PetCategory(name='狗狗', description='各种犬类宠物', icon_url='/static/images/categories/dog.png', sort_order=1),
                    PetCategory(name='猫咪', description='各种猫类宠物', icon_url='/static/images/categories/cat.png', sort_order=2),
                    PetCategory(name='小宠', description='兔子、仓鼠等小型宠物', icon_url='/static/images/categories/small.png', sort_order=3),
                    PetCategory(name='鸟类', description='各种鸟类宠物', icon_url='/static/images/categories/bird.png', sort_order=4),
                    PetCategory(name='水族', description='鱼类、龟类等水生宠物', icon_url='/static/images/categories/fish.png', sort_order=5),
                    PetCategory(name='其他', description='其他类型宠物', icon_url='/static/images/categories/other.png', sort_order=6)
                ]
                for category in categories:
                    db.session.add(category)
                
                # 插入默认系统配置
                settings = [
                    SystemSetting(setting_key='site_name', setting_value='宠物领养平台', description='网站名称', setting_type='string', is_public=True),
                    SystemSetting(setting_key='site_description', setting_value='专业的宠物领养服务平台', description='网站描述', setting_type='string', is_public=True),
                    SystemSetting(setting_key='max_pets_per_user', setting_value='10', description='每个用户最多可发布宠物数量', setting_type='number', is_public=False),
                    SystemSetting(setting_key='application_review_timeout', setting_value='7', description='申请审核超时天数', setting_type='number', is_public=False),
                    SystemSetting(setting_key='enable_email_notifications', setting_value='true', description='是否启用邮件通知', setting_type='boolean', is_public=False),
                    SystemSetting(setting_key='enable_sms_notifications', setting_value='false', description='是否启用短信通知', setting_type='boolean', is_public=False),
                    SystemSetting(setting_key='adoption_fee_min', setting_value='0', description='最低领养费用', setting_type='number', is_public=True),
                    SystemSetting(setting_key='adoption_fee_max', setting_value='10000', description='最高领养费用', setting_type='number', is_public=True)
                ]
                for setting in settings:
                    db.session.add(setting)
                
                db.session.commit()
                print("默认数据插入成功！")
                
        except Exception as e:
            db.session.rollback()
            print(f"插入默认数据失败: {e}")
    
    @staticmethod
    def create_indexes():
        """创建数据库索引"""
        # 这里可以添加额外的索引创建逻辑
        pass
    
    @staticmethod
    def backup_database():
        """备份数据库"""
        # 实现数据库备份逻辑
        pass
    
    @staticmethod
    def get_connection_status():
        """获取数据库连接状态"""
        try:
            db.session.execute('SELECT 1')
            return True
        except Exception:
            return False