from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from flask_bcrypt import Bcrypt
from backend.models.models import db, User, Product, Category, Order, OrderItem, CustomerBehavior
from backend.services.recommendation_engine import RecommendationEngine, BehaviorAnalyzer
import uuid

api = Blueprint('api', __name__)
bcrypt = Bcrypt()
engine = RecommendationEngine()
analyzer = BehaviorAnalyzer()


# ── Auth ──────────────────────────────────────────────────────────────────────

@api.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(
        username=data['username'], email=data['email'], password_hash=pw,
        age=data.get('age'), gender=data.get('gender'), location=data.get('location')
    )
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=user.id)
    return jsonify({'token': token, 'user': user.to_dict()}), 201


@api.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    token = create_access_token(identity=user.id)
    return jsonify({'token': token, 'user': user.to_dict()})


@api.route('/auth/me', methods=['GET'])
@jwt_required()
def me():
    user = User.query.get(get_jwt_identity())
    return jsonify(user.to_dict())


# ── Products ──────────────────────────────────────────────────────────────────

@api.route('/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category')
    search = request.args.get('search', '')
    sort = request.args.get('sort', 'rating')

    q = Product.query
    if category:
        cat = Category.query.filter_by(name=category).first()
        if cat:
            q = q.filter_by(category_id=cat.id)
    if search:
        q = q.filter(Product.name.ilike(f'%{search}%'))
    if sort == 'price_asc':
        q = q.order_by(Product.price.asc())
    elif sort == 'price_desc':
        q = q.order_by(Product.price.desc())
    elif sort == 'rating':
        q = q.order_by(Product.rating.desc())
    elif sort == 'newest':
        q = q.order_by(Product.created_at.desc())

    pag = q.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        'products': [p.to_dict() for p in pag.items],
        'total': pag.total,
        'pages': pag.pages,
        'current_page': page
    })


@api.route('/products/<int:pid>', methods=['GET'])
def get_product(pid):
    p = Product.query.get_or_404(pid)
    return jsonify(p.to_dict())


@api.route('/products/<int:pid>/similar', methods=['GET'])
def similar_products(pid):
    products = Product.query.all()
    recs = engine.content_based_filtering(pid, products, top_n=6)
    return jsonify([p.to_dict() for p in recs if p.id != pid])


# ── Categories ───────────────────────────────────────────────────────────────

@api.route('/categories', methods=['GET'])
def get_categories():
    cats = Category.query.all()
    return jsonify([c.to_dict() for c in cats])


# ── Recommendations ──────────────────────────────────────────────────────────

@api.route('/recommendations', methods=['GET'])
@jwt_required()
def get_recommendations():
    user_id = get_jwt_identity()
    method = request.args.get('method', 'collaborative')
    top_n = request.args.get('top_n', 8, type=int)
    behaviors = CustomerBehavior.query.all()
    products = Product.query.all()

    if method == 'collaborative':
        recs = engine.collaborative_filtering(user_id, behaviors, products, top_n)
    elif method == 'content':
        last = CustomerBehavior.query.filter_by(user_id=user_id).order_by(CustomerBehavior.timestamp.desc()).first()
        pid = last.product_id if last else (products[0].id if products else None)
        recs = engine.content_based_filtering(pid, products, top_n) if pid else []
    elif method == 'svd':
        recs = engine.matrix_factorization(user_id, behaviors, products, top_n)
    else:
        recs = engine.popular_products(behaviors, products, top_n)

    return jsonify({'recommendations': [p.to_dict() for p in recs], 'method': method})


@api.route('/recommendations/trending', methods=['GET'])
def trending():
    behaviors = CustomerBehavior.query.all()
    products = Product.query.all()
    recs = engine.popular_products(behaviors, products, top_n=8)
    return jsonify([p.to_dict() for p in recs])


# ── Behavior Tracking ─────────────────────────────────────────────────────────

@api.route('/behavior', methods=['POST'])
@jwt_required()
def track_behavior():
    user_id = get_jwt_identity()
    data = request.get_json()
    b = CustomerBehavior(
        user_id=user_id,
        product_id=data['product_id'],
        action=data['action'],
        rating=data.get('rating'),
        session_id=data.get('session_id', str(uuid.uuid4()))
    )
    db.session.add(b)
    db.session.commit()
    return jsonify({'success': True})


# ── Orders ────────────────────────────────────────────────────────────────────

@api.route('/orders', methods=['POST'])
@jwt_required()
def create_order():
    user_id = get_jwt_identity()
    data = request.get_json()
    items_data = data.get('items', [])
    if not items_data:
        return jsonify({'error': 'No items'}), 400

    total = 0
    order = Order(user_id=user_id, total_amount=0, status='pending')
    db.session.add(order)
    db.session.flush()

    for item in items_data:
        p = Product.query.get(item['product_id'])
        if p:
            qty = item.get('quantity', 1)
            total += p.price * qty
            oi = OrderItem(order_id=order.id, product_id=p.id, quantity=qty, price=p.price)
            db.session.add(oi)
            b = CustomerBehavior(user_id=user_id, product_id=p.id, action='purchase', session_id=str(uuid.uuid4()))
            db.session.add(b)

    order.total_amount = round(total, 2)
    order.status = 'completed'
    db.session.commit()
    return jsonify(order.to_dict()), 201


@api.route('/orders/history', methods=['GET'])
@jwt_required()
def order_history():
    user_id = get_jwt_identity()
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


# ── Analytics ─────────────────────────────────────────────────────────────────

@api.route('/analytics/overview', methods=['GET'])
@jwt_required()
def analytics_overview():
    users = User.query.all()
    products = Product.query.all()
    orders = Order.query.all()
    behaviors = CustomerBehavior.query.all()

    total_revenue = sum(o.total_amount for o in orders if o.status == 'completed')
    action_dist = {}
    for b in behaviors:
        action_dist[b.action] = action_dist.get(b.action, 0) + 1

    return jsonify({
        'total_users': len(users),
        'total_products': len(products),
        'total_orders': len(orders),
        'total_revenue': round(total_revenue, 2),
        'total_behaviors': len(behaviors),
        'action_distribution': action_dist
    })


@api.route('/analytics/sales-trend', methods=['GET'])
@jwt_required()
def sales_trend():
    orders = Order.query.filter_by(status='completed').all()
    trend = analyzer.get_sales_trend(orders)
    return jsonify(trend)


@api.route('/analytics/user-segments', methods=['GET'])
@jwt_required()
def user_segments():
    users = User.query.all()
    behaviors = CustomerBehavior.query.all()
    orders = Order.query.all()
    segments = analyzer.analyze_user_segments(users, behaviors, orders)

    seg_counts = {}
    for uid, data in segments.items():
        s = data.get('segment', 'Unknown')
        seg_counts[s] = seg_counts.get(s, 0) + 1

    return jsonify({'segments': seg_counts, 'total_users': len(users)})


@api.route('/analytics/product-performance', methods=['GET'])
@jwt_required()
def product_performance():
    products = Product.query.all()
    behaviors = CustomerBehavior.query.all()
    orders = Order.query.all()
    metrics = analyzer.analyze_product_performance(products, behaviors, orders)

    top = sorted(metrics.items(), key=lambda x: x[1]['revenue'], reverse=True)[:10]
    return jsonify({'top_products': [{'id': k, **v} for k, v in top]})


@api.route('/analytics/category-distribution', methods=['GET'])
@jwt_required()
def category_distribution():
    behaviors = CustomerBehavior.query.all()
    products = Product.query.all()
    dist = analyzer.get_category_distribution(behaviors, products)
    return jsonify(dist)


@api.route('/analytics/behavior-heatmap', methods=['GET'])
@jwt_required()
def behavior_heatmap():
    behaviors = CustomerBehavior.query.all()
    hourly = {}
    for b in behaviors:
        hour = b.timestamp.hour
        day = b.timestamp.strftime('%A')
        key = f'{day}-{hour}'
        hourly[key] = hourly.get(key, 0) + 1

    return jsonify(hourly)
