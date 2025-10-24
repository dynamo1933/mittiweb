from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json
import uuid

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mittiweb.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Database Models
class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    permissions = db.Column(db.Text)  # JSON string of permissions

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(15))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), default=2)  # Default to customer
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    role = db.relationship('Role', backref='users')
    projects = db.relationship('Project', backref='user', lazy='dynamic')
    testimonials = db.relationship('Testimonial', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role and self.role.name == 'admin'
    
    def is_customer(self):
        return self.role and self.role.name == 'customer'

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    template_type = db.Column(db.String(50), nullable=False)
    custom_config = db.Column(db.Text)  # JSON string of customizations
    status = db.Column(db.String(20), default='draft')  # draft, in_progress, completed, published
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'template_type': self.template_type,
            'custom_config': json.loads(self.custom_config) if self.custom_config else {},
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class ContactSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    business_type = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='new')  # new, contacted, closed

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'business_type': self.business_type,
            'message': self.message,
            'created_at': self.created_at.isoformat(),
            'status': self.status
        }

class BlogPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(250), unique=True, nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.String(500))
    featured_image = db.Column(db.String(200))
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50), default='general')
    tags = db.Column(db.String(200))  # Comma-separated tags
    is_published = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    author = db.relationship('User', backref='blog_posts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'content': self.content,
            'excerpt': self.excerpt,
            'featured_image': self.featured_image,
            'author': self.author.first_name + ' ' + self.author.last_name if self.author else 'Unknown',
            'category': self.category,
            'tags': self.tags.split(',') if self.tags else [],
            'is_published': self.is_published,
            'views': self.views,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class FAQ(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'category': self.category,
            'order': self.order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class KnowledgeBase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')
    tags = db.Column(db.String(200))
    is_published = db.Column(db.Boolean, default=True)
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'category': self.category,
            'tags': self.tags.split(',') if self.tags else [],
            'is_published': self.is_published,
            'views': self.views,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Testimonial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    client_company = db.Column(db.String(100))
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, default=5)  # 1-5 stars
    project_type = db.Column(db.String(50))
    is_featured = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'client_name': self.client_name,
            'client_company': self.client_company,
            'content': self.content,
            'rating': self.rating,
            'project_type': self.project_type,
            'is_featured': self.is_featured,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }

class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(200))
    project_url = db.Column(db.String(200))
    template_type = db.Column(db.String(50))
    category = db.Column(db.String(50))
    is_featured = db.Column(db.Boolean, default=False)
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image_url': self.image_url,
            'project_url': self.project_url,
            'template_type': self.template_type,
            'category': self.category,
            'is_featured': self.is_featured,
            'is_published': self.is_published,
            'created_at': self.created_at.isoformat()
        }

# Template data for live preview
TEMPLATES = {
    'restaurant': {
        'name': 'Restaurant Website',
        'description': 'Perfect for restaurants, cafes, and food businesses',
        'features': ['Menu Display', 'Online Reservations', 'Contact Info', 'Gallery'],
        'preview_url': '/preview/restaurant',
        'price': 5000,
        'category': 'food',
        'customization_options': {
            'colors': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Montserrat', 'Poppins'],
            'layouts': ['classic', 'modern', 'minimalist', 'elegant']
        }
    },
    'salon': {
        'name': 'Salon Website',
        'description': 'Ideal for salons, spas, and beauty services',
        'features': ['Service Gallery', 'Booking System', 'Price List', 'Testimonials'],
        'preview_url': '/preview/salon',
        'price': 5000,
        'category': 'beauty',
        'customization_options': {
            'colors': ['#FF69B4', '#FF1493', '#DA70D6', '#9370DB', '#8A2BE2'],
            'fonts': ['Playfair Display', 'Dancing Script', 'Great Vibes', 'Satisfy', 'Pacifico'],
            'layouts': ['elegant', 'modern', 'vintage', 'minimalist']
        }
    },
    'grocery': {
        'name': 'Grocery Shop Website',
        'description': 'Great for grocery stores and retail businesses',
        'features': ['Product Catalog', 'Store Hours', 'Location Map', 'Contact Form'],
        'preview_url': '/preview/grocery',
        'price': 5000,
        'category': 'retail',
        'customization_options': {
            'colors': ['#228B22', '#32CD32', '#00FF7F', '#90EE90', '#98FB98'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Source Sans Pro', 'Nunito'],
            'layouts': ['grid', 'list', 'card', 'modern']
        }
    },
    'medical': {
        'name': 'Medical Website',
        'description': 'Professional websites for doctors, clinics, and healthcare providers',
        'features': ['Appointment Booking', 'Doctor Profiles', 'Services', 'Patient Portal'],
        'preview_url': '/preview/medical',
        'price': 7500,
        'category': 'healthcare',
        'customization_options': {
            'colors': ['#4169E1', '#1E90FF', '#00BFFF', '#87CEEB', '#B0E0E6'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Source Sans Pro', 'Inter'],
            'layouts': ['professional', 'clean', 'modern', 'minimalist']
        }
    },
    'education': {
        'name': 'Education Website',
        'description': 'Perfect for schools, colleges, and educational institutions',
        'features': ['Course Catalog', 'Student Portal', 'Faculty Directory', 'News & Events'],
        'preview_url': '/preview/education',
        'price': 6000,
        'category': 'education',
        'customization_options': {
            'colors': ['#FF8C00', '#FFA500', '#FFD700', '#FFFF00', '#ADFF2F'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Source Sans Pro', 'Nunito'],
            'layouts': ['academic', 'modern', 'traditional', 'creative']
        }
    },
    'ecommerce': {
        'name': 'E-commerce Website',
        'description': 'Complete online store solution for selling products',
        'features': ['Product Catalog', 'Shopping Cart', 'Payment Gateway', 'Order Management'],
        'preview_url': '/preview/ecommerce',
        'price': 10000,
        'category': 'ecommerce',
        'customization_options': {
            'colors': ['#FF4500', '#FF6347', '#FF7F50', '#FFA07A', '#FFB6C1'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Montserrat', 'Poppins'],
            'layouts': ['shop', 'grid', 'list', 'modern']
        }
    },
    'realestate': {
        'name': 'Real Estate Website',
        'description': 'Professional websites for real estate agents and agencies',
        'features': ['Property Listings', 'Search Filters', 'Virtual Tours', 'Contact Forms'],
        'preview_url': '/preview/realestate',
        'price': 8000,
        'category': 'realestate',
        'customization_options': {
            'colors': ['#8B4513', '#A0522D', '#D2691E', '#CD853F', '#DEB887'],
            'fonts': ['Roboto', 'Open Sans', 'Lato', 'Source Sans Pro', 'Inter'],
            'layouts': ['property', 'modern', 'classic', 'minimalist']
        }
    }
}

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    try:
        data = request.get_json()
        
        # Check if data is valid JSON
        if not data:
            return jsonify({'error': 'Invalid request data'}), 400
        
        # Validate required fields
        required_fields = ['name', 'phone', 'business_type', 'message']
        for field in required_fields:
            if not data.get(field) or not str(data.get(field)).strip():
                return jsonify({'error': f'{field} is required'}), 400
        
        # Additional validation
        if len(data['name'].strip()) < 2:
            return jsonify({'error': 'Name must be at least 2 characters long'}), 400
        
        if len(data['message'].strip()) < 10:
            return jsonify({'error': 'Message must be at least 10 characters long'}), 400
        
        # Create new contact submission
        contact = ContactSubmission(
            name=data['name'].strip(),
            phone=data['phone'].strip(),
            business_type=data['business_type'].strip(),
            message=data['message'].strip()
        )
        
        db.session.add(contact)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Thank you! We will contact you soon.',
            'contact_id': contact.id
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Contact form error: {str(e)}")  # Log the error
        return jsonify({'error': 'An error occurred. Please try again.'}), 500

@app.route('/api/templates')
def get_templates():
    return jsonify(TEMPLATES)

@app.route('/preview/<template_type>')
def template_preview(template_type):
    if template_type not in TEMPLATES:
        return "Template not found", 404
    
    template_data = TEMPLATES[template_type]
    return render_template(f'previews/{template_type}.html', template=template_data)

@app.route('/api/admin/contacts')
def get_contacts():
    """Admin endpoint to view all contact submissions"""
    contacts = ContactSubmission.query.order_by(ContactSubmission.created_at.desc()).all()
    return jsonify([contact.to_dict() for contact in contacts])

@app.route('/admin')
@login_required
def admin_panel():
    """Admin panel to view contact submissions"""
    if not current_user.is_admin():
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('index'))
    return render_template('admin.html')

# Authentication Routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['username', 'email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone=data.get('phone', ''),
            role_id=2  # Default to customer role
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        
        return jsonify({
            'success': True,
            'message': 'Registration successful!',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role.name if user.role else 'customer'
            }
        })
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        
        user = User.query.filter_by(username=data['username']).first()
        
        if user and user.check_password(data['password']):
            if not user.is_active:
                return jsonify({'error': 'Account is deactivated'}), 400
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user)
            
            return jsonify({
                'success': True,
                'message': 'Login successful!',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role.name if user.role else 'customer'
                }
            })
        else:
            return jsonify({'error': 'Invalid username or password'}), 401
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Customer dashboard to track website progress"""
    projects = Project.query.filter_by(user_id=current_user.id).order_by(Project.updated_at.desc()).all()
    return render_template('dashboard.html', projects=projects)

# Project Management Routes
@app.route('/api/projects', methods=['GET', 'POST'])
@login_required
def manage_projects():
    if request.method == 'POST':
        data = request.get_json()
        
        project = Project(
            user_id=current_user.id,
            name=data['name'],
            description=data.get('description', ''),
            template_type=data['template_type'],
            custom_config=json.dumps(data.get('custom_config', {}))
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Project created successfully!',
            'project': project.to_dict()
        })
    
    # GET request - return user's projects
    projects = Project.query.filter_by(user_id=current_user.id).order_by(Project.updated_at.desc()).all()
    return jsonify([project.to_dict() for project in projects])

@app.route('/api/projects/<int:project_id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
def manage_project(project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user.id).first()
    
    if not project:
        return jsonify({'error': 'Project not found'}), 404
    
    if request.method == 'GET':
        return jsonify(project.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        project.name = data.get('name', project.name)
        project.description = data.get('description', project.description)
        project.template_type = data.get('template_type', project.template_type)
        project.custom_config = json.dumps(data.get('custom_config', {}))
        project.status = data.get('status', project.status)
        project.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Project updated successfully!',
            'project': project.to_dict()
        })
    
    elif request.method == 'DELETE':
        db.session.delete(project)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Project deleted successfully!'
        })

# Template Customization Routes
@app.route('/api/templates/<template_type>/customize', methods=['POST'])
@login_required
def customize_template(template_type):
    if template_type not in TEMPLATES:
        return jsonify({'error': 'Template not found'}), 404
    
    data = request.get_json()
    custom_config = {
        'colors': data.get('colors', {}),
        'fonts': data.get('fonts', {}),
        'layouts': data.get('layouts', {}),
        'custom_css': data.get('custom_css', '')
    }
    
    return jsonify({
        'success': True,
        'custom_config': custom_config,
        'preview_url': f'/preview/{template_type}?custom={json.dumps(custom_config)}'
    })

@app.route('/api/templates/compare', methods=['POST'])
def compare_templates():
    data = request.get_json()
    template_ids = data.get('template_ids', [])
    
    if len(template_ids) < 2:
        return jsonify({'error': 'At least 2 templates required for comparison'}), 400
    
    comparison_data = []
    for template_id in template_ids:
        if template_id in TEMPLATES:
            template = TEMPLATES[template_id]
            comparison_data.append({
                'id': template_id,
                'name': template['name'],
                'description': template['description'],
                'features': template['features'],
                'price': template['price'],
                'category': template['category']
            })
    
    return jsonify({
        'success': True,
        'comparison': comparison_data
    })

# Blog Routes
@app.route('/blog')
def blog():
    """List all published blog posts"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    
    query = BlogPost.query.filter_by(is_published=True)
    if category:
        query = query.filter_by(category=category)
    
    posts = query.order_by(BlogPost.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('blog/list.html', posts=posts, category=category)

@app.route('/blog/<slug>')
def blog_post(slug):
    """View individual blog post"""
    # Sample blog posts data (same as in the blog list)
    sample_posts = {
        '10-essential-web-design-tips-small-businesses': {
            'id': 1,
            'title': '10 Essential Web Design Tips for Small Businesses',
            'slug': '10-essential-web-design-tips-small-businesses',
            'excerpt': 'Learn the fundamental web design principles that can help your small business website stand out and convert visitors into customers.',
            'content': '''
                <p>Creating an effective website for your small business doesn't have to be complicated. With the right approach and attention to key design principles, you can create a website that not only looks professional but also drives results for your business.</p>
                
                <h2>1. Keep It Simple and Clean</h2>
                <p>A cluttered website can overwhelm visitors and make it difficult for them to find what they're looking for. Focus on clean, minimalist design that highlights your most important content.</p>
                
                <h2>2. Make It Mobile-Friendly</h2>
                <p>With more than half of all web traffic coming from mobile devices, your website must be responsive and work well on all screen sizes.</p>
                
                <h2>3. Use High-Quality Images</h2>
                <p>Professional, high-quality images can make a huge difference in how your website is perceived. Invest in good photography or use high-quality stock images.</p>
                
                <h2>4. Optimize for Speed</h2>
                <p>Website speed is crucial for user experience and SEO. Optimize images, use a good hosting provider, and minimize the use of heavy scripts.</p>
                
                <h2>5. Clear Call-to-Actions</h2>
                <p>Make it easy for visitors to take action by including clear, prominent call-to-action buttons throughout your website.</p>
                
                <h2>6. Easy Navigation</h2>
                <p>Your website's navigation should be intuitive and easy to use. Keep it simple and organized logically.</p>
                
                <h2>7. Consistent Branding</h2>
                <p>Use consistent colors, fonts, and messaging throughout your website to reinforce your brand identity.</p>
                
                <h2>8. Contact Information</h2>
                <p>Make sure your contact information is easy to find and up-to-date. Consider including multiple ways for customers to reach you.</p>
                
                <h2>9. Testimonials and Reviews</h2>
                <p>Include customer testimonials and reviews to build trust and credibility with potential customers.</p>
                
                <h2>10. Regular Updates</h2>
                <p>Keep your website content fresh and up-to-date. Regular updates show that your business is active and engaged.</p>
                
                <p>By following these essential web design tips, you can create a website that effectively represents your small business and helps you achieve your goals online.</p>
            ''',
            'category': 'web-design',
            'featured_image': '/static/images/blog/featured-blog.jpg',
            'author': 'Admin',
            'created_at': datetime(2024, 1, 15),
            'featured': True,
            'views': 1234,
            'likes': 89,
            'read_time': '5 min read'
        },
        'seo-strategies-that-actually-work-2024': {
            'id': 2,
            'title': 'SEO Strategies That Actually Work in 2024',
            'slug': 'seo-strategies-that-actually-work-2024',
            'excerpt': 'Discover the latest SEO techniques that are proven to improve your website\'s search engine rankings and drive organic traffic.',
            'content': '''
                <p>Search Engine Optimization (SEO) is constantly evolving, and what worked last year might not work today. Here are the proven SEO strategies that are working in 2024.</p>
                
                <h2>1. Focus on User Experience</h2>
                <p>Google prioritizes websites that provide excellent user experience. This includes fast loading times, mobile responsiveness, and easy navigation.</p>
                
                <h2>2. Create High-Quality Content</h2>
                <p>Content is still king in SEO. Focus on creating valuable, original content that answers your audience's questions and provides real value.</p>
                
                <h2>3. Optimize for Featured Snippets</h2>
                <p>Featured snippets are becoming increasingly important. Structure your content to answer specific questions clearly and concisely.</p>
                
                <h2>4. Build Quality Backlinks</h2>
                <p>Focus on earning high-quality backlinks from authoritative websites in your industry rather than buying cheap links.</p>
                
                <h2>5. Optimize for Voice Search</h2>
                <p>With the rise of voice assistants, optimize your content for natural language queries and conversational search terms.</p>
                
                <h2>6. Use Schema Markup</h2>
                <p>Implement structured data to help search engines understand your content better and potentially display rich snippets.</p>
                
                <h2>7. Improve Core Web Vitals</h2>
                <p>Google's Core Web Vitals are crucial ranking factors. Focus on improving loading performance, interactivity, and visual stability.</p>
                
                <h2>8. Local SEO Optimization</h2>
                <p>If you have a local business, optimize for local search by claiming your Google My Business listing and getting local citations.</p>
                
                <h2>9. Use Long-Tail Keywords</h2>
                <p>Target specific, long-tail keywords that are less competitive but more likely to convert.</p>
                
                <h2>10. Monitor and Analyze</h2>
                <p>Regularly monitor your SEO performance using tools like Google Analytics and Search Console to identify areas for improvement.</p>
                
                <p>By implementing these SEO strategies consistently, you can improve your website's visibility in search results and drive more organic traffic to your business.</p>
            ''',
            'category': 'seo',
            'featured_image': '/static/images/blog/business-blog.jpg',
            'author': 'Admin',
            'created_at': datetime(2024, 1, 12),
            'featured': False,
            'views': 987,
            'likes': 67,
            'read_time': '7 min read'
        }
    }
    
    post = sample_posts.get(slug)
    if not post:
        return "Post not found", 404
    
    return render_template('blog/post.html', post=post)

@app.route('/api/blog', methods=['GET', 'POST'])
@login_required
def manage_blog():
    if request.method == 'POST':
        if not current_user.is_admin():
            return jsonify({'error': 'Admin privileges required'}), 403
        
        data = request.get_json()
        
        # Generate slug from title
        slug = data['title'].lower().replace(' ', '-').replace('_', '-')
        slug = ''.join(c for c in slug if c.isalnum() or c == '-')
        
        post = BlogPost(
            title=data['title'],
            slug=slug,
            content=data['content'],
            excerpt=data.get('excerpt', ''),
            featured_image=data.get('featured_image', ''),
            author_id=current_user.id,
            category=data.get('category', 'general'),
            tags=','.join(data.get('tags', [])),
            is_published=data.get('is_published', False)
        )
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Blog post created successfully!',
            'post': post.to_dict()
        })
    
    # GET request
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    return jsonify([post.to_dict() for post in posts])

# FAQ Routes
@app.route('/faq')
def faq():
    """Display FAQ page"""
    category = request.args.get('category', '')
    
    query = FAQ.query.filter_by(is_active=True)
    if category:
        query = query.filter_by(category=category)
    
    faqs = query.order_by(FAQ.order, FAQ.created_at.desc()).all()
    categories = db.session.query(FAQ.category).filter_by(is_active=True).distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('faq.html', faqs=faqs, categories=categories, selected_category=category)

@app.route('/api/faq', methods=['GET', 'POST'])
@login_required
def manage_faq():
    if request.method == 'POST':
        if not current_user.is_admin():
            return jsonify({'error': 'Admin privileges required'}), 403
        
        data = request.get_json()
        
        faq = FAQ(
            question=data['question'],
            answer=data['answer'],
            category=data.get('category', 'general'),
            order=data.get('order', 0)
        )
        
        db.session.add(faq)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'FAQ created successfully!',
            'faq': faq.to_dict()
        })
    
    # GET request
    faqs = FAQ.query.filter_by(is_active=True).order_by(FAQ.order, FAQ.created_at.desc()).all()
    return jsonify([faq.to_dict() for faq in faqs])

# Knowledge Base Routes
@app.route('/knowledge-base')
def knowledge_base():
    """Display knowledge base"""
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = KnowledgeBase.query.filter_by(is_published=True)
    
    if search:
        query = query.filter(
            db.or_(
                KnowledgeBase.title.contains(search),
                KnowledgeBase.content.contains(search),
                KnowledgeBase.tags.contains(search)
            )
        )
    
    if category:
        query = query.filter_by(category=category)
    
    articles = query.order_by(KnowledgeBase.created_at.desc()).all()
    categories = db.session.query(KnowledgeBase.category).filter_by(is_published=True).distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('knowledge_base.html', articles=articles, categories=categories, 
                         selected_category=category, search=search)

@app.route('/api/knowledge-base', methods=['GET', 'POST'])
@login_required
def manage_knowledge_base():
    if request.method == 'POST':
        if not current_user.is_admin():
            return jsonify({'error': 'Admin privileges required'}), 403
        
        data = request.get_json()
        
        article = KnowledgeBase(
            title=data['title'],
            content=data['content'],
            category=data.get('category', 'general'),
            tags=','.join(data.get('tags', [])),
            is_published=data.get('is_published', True)
        )
        
        db.session.add(article)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Knowledge base article created successfully!',
            'article': article.to_dict()
        })
    
    # GET request
    articles = KnowledgeBase.query.filter_by(is_published=True).order_by(KnowledgeBase.created_at.desc()).all()
    return jsonify([article.to_dict() for article in articles])

# Testimonials Routes
@app.route('/testimonials')
def testimonials():
    """Display testimonials page"""
    featured = request.args.get('featured', 'false').lower() == 'true'
    
    query = Testimonial.query.filter_by(is_approved=True)
    if featured:
        query = query.filter_by(is_featured=True)
    
    testimonials = query.order_by(Testimonial.created_at.desc()).all()
    
    return render_template('testimonials.html', testimonials=testimonials, featured=featured)

@app.route('/api/testimonials', methods=['GET', 'POST'])
def manage_testimonials():
    if request.method == 'POST':
        data = request.get_json()
        
        testimonial = Testimonial(
            user_id=current_user.id if current_user.is_authenticated else None,
            client_name=data['client_name'],
            client_company=data.get('client_company', ''),
            content=data['content'],
            rating=data.get('rating', 5),
            project_type=data.get('project_type', '')
        )
        
        db.session.add(testimonial)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Testimonial submitted successfully! It will be reviewed before publishing.',
            'testimonial': testimonial.to_dict()
        })
    
    # GET request
    testimonials = Testimonial.query.filter_by(is_approved=True).order_by(Testimonial.created_at.desc()).all()
    return jsonify([testimonial.to_dict() for testimonial in testimonials])

# Portfolio Routes
@app.route('/portfolio')
def portfolio():
    """Display portfolio page"""
    category = request.args.get('category', '')
    featured = request.args.get('featured', 'false').lower() == 'true'
    
    query = Portfolio.query.filter_by(is_published=True)
    
    if category:
        query = query.filter_by(category=category)
    
    if featured:
        query = query.filter_by(is_featured=True)
    
    portfolios = query.order_by(Portfolio.created_at.desc()).all()
    categories = db.session.query(Portfolio.category).filter_by(is_published=True).distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('portfolio.html', portfolios=portfolios, categories=categories, 
                         selected_category=category, featured=featured)

@app.route('/api/portfolio', methods=['GET', 'POST'])
@login_required
def manage_portfolio():
    if request.method == 'POST':
        if not current_user.is_admin():
            return jsonify({'error': 'Admin privileges required'}), 403
        
        data = request.get_json()
        
        portfolio = Portfolio(
            title=data['title'],
            description=data.get('description', ''),
            image_url=data.get('image_url', ''),
            project_url=data.get('project_url', ''),
            template_type=data.get('template_type', ''),
            category=data.get('category', ''),
            is_featured=data.get('is_featured', False)
        )
        
        db.session.add(portfolio)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Portfolio item created successfully!',
            'portfolio': portfolio.to_dict()
        })
    
    # GET request
    portfolios = Portfolio.query.filter_by(is_published=True).order_by(Portfolio.created_at.desc()).all()
    return jsonify([portfolio.to_dict() for portfolio in portfolios])

# Initialize default data
def init_default_data():
    """Initialize default roles and admin user"""
    with app.app_context():
        # Create roles if they don't exist
        admin_role = Role.query.filter_by(name='admin').first()
        if not admin_role:
            admin_role = Role(
                name='admin',
                description='Administrator with full access',
                permissions=json.dumps(['manage_users', 'manage_content', 'manage_templates', 'view_analytics'])
            )
            db.session.add(admin_role)
        
        customer_role = Role.query.filter_by(name='customer').first()
        if not customer_role:
            customer_role = Role(
                name='customer',
                description='Regular customer with project access',
                permissions=json.dumps(['create_projects', 'view_own_projects', 'submit_testimonials'])
            )
            db.session.add(customer_role)
        
        # Create default admin user if it doesn't exist
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@mittiweb.com',
                first_name='Admin',
                last_name='User',
                phone='+91-9876543210',
                role_id=1  # Admin role
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
        
        db.session.commit()


# Create database tables and initialize default data
with app.app_context():
    db.create_all()
    init_default_data()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
