import random
from datetime import datetime, timedelta
from faker import Faker
from flask_bcrypt import Bcrypt

fake = Faker()
bcrypt = Bcrypt()

CATEGORIES = [
    ('Electronics', 'Gadgets, devices, and tech accessories'),
    ('Clothing', 'Fashion for men, women, and kids'),
    ('Books', 'Fiction, non-fiction, and educational'),
    ('Home & Kitchen', 'Furniture, appliances, and decor'),
    ('Sports', 'Equipment, apparel, and accessories'),
    ('Beauty', 'Skincare, makeup, and personal care'),
    ('Toys', 'Games and toys for all ages'),
    ('Grocery', 'Fresh produce and pantry staples'),
]

PRODUCTS = {
    'Electronics': [
        ('Wireless Bluetooth Headphones', 89.99, ['audio', 'wireless', 'music']),
        ('4K Smart TV 55"', 499.99, ['television', '4k', 'smart']),
        ('Gaming Mechanical Keyboard', 129.99, ['gaming', 'keyboard', 'mechanical']),
        ('USB-C Fast Charger', 29.99, ['charger', 'usb-c', 'fast']),
        ('Portable Power Bank 20000mAh', 49.99, ['battery', 'portable', 'charging']),
        ('Noise Cancelling Earbuds', 149.99, ['audio', 'wireless', 'noise-cancel']),
        ('Smartwatch Pro Series', 199.99, ['wearable', 'fitness', 'smart']),
        ('Webcam HD 1080p', 69.99, ['camera', 'video', 'streaming']),
    ],
    'Clothing': [
        ('Classic Denim Jacket', 59.99, ['denim', 'jacket', 'casual']),
        ('Slim Fit Chinos', 39.99, ['pants', 'formal', 'slim']),
        ('Running Sports Shoes', 79.99, ['shoes', 'sports', 'running']),
        ('Floral Summer Dress', 44.99, ['dress', 'summer', 'floral']),
        ('Leather Belt Classic', 24.99, ['belt', 'leather', 'accessories']),
        ('Wool Blend Sweater', 54.99, ['sweater', 'winter', 'wool']),
        ('Athletic Yoga Pants', 34.99, ['yoga', 'fitness', 'comfortable']),
        ('Formal Dress Shirt', 49.99, ['shirt', 'formal', 'office']),
    ],
    'Books': [
        ('Python for Data Science', 39.99, ['programming', 'python', 'data']),
        ('The Art of Thinking Clearly', 14.99, ['psychology', 'thinking', 'self-help']),
        ('Machine Learning Fundamentals', 49.99, ['ml', 'ai', 'technical']),
        ('Atomic Habits', 16.99, ['habits', 'productivity', 'self-help']),
        ('Deep Work', 15.99, ['productivity', 'focus', 'work']),
        ('Clean Code', 44.99, ['programming', 'software', 'best-practices']),
        ('The Design of Everyday Things', 19.99, ['design', 'ux', 'psychology']),
        ('Zero to One', 17.99, ['startup', 'business', 'innovation']),
    ],
    'Home & Kitchen': [
        ('Air Fryer 5.5L Digital', 89.99, ['cooking', 'air-fryer', 'kitchen']),
        ('Bamboo Cutting Board Set', 29.99, ['kitchen', 'bamboo', 'eco']),
        ('Memory Foam Pillow', 39.99, ['sleep', 'pillow', 'comfort']),
        ('Electric Kettle 1.7L', 34.99, ['kettle', 'kitchen', 'electric']),
        ('Non-stick Frying Pan', 44.99, ['cookware', 'non-stick', 'kitchen']),
        ('Scented Candle Set', 24.99, ['candle', 'home', 'relaxation']),
        ('Stainless Steel Water Bottle', 19.99, ['bottle', 'eco', 'hydration']),
        ('Robotic Vacuum Cleaner', 199.99, ['robot', 'vacuum', 'smart']),
    ],
    'Sports': [
        ('Yoga Mat Premium', 34.99, ['yoga', 'fitness', 'mat']),
        ('Resistance Bands Set', 24.99, ['fitness', 'bands', 'workout']),
        ('Adjustable Dumbbells', 129.99, ['weights', 'strength', 'fitness']),
        ('Cycling Helmet', 59.99, ['cycling', 'safety', 'helmet']),
        ('Swimming Goggles Pro', 19.99, ['swimming', 'goggles', 'sport']),
        ('Tennis Racket Carbon', 89.99, ['tennis', 'racket', 'sport']),
        ('Jump Rope Speed', 14.99, ['cardio', 'jump-rope', 'fitness']),
        ('Foam Roller Recovery', 29.99, ['recovery', 'massage', 'fitness']),
    ],
    'Beauty': [
        ('Vitamin C Serum', 29.99, ['skincare', 'vitamin-c', 'brightening']),
        ('Moisturizing Face Cream', 24.99, ['moisturizer', 'skincare', 'hydration']),
        ('Natural Lip Balm Set', 12.99, ['lips', 'natural', 'care']),
        ('Hair Growth Shampoo', 19.99, ['hair', 'growth', 'shampoo']),
        ('Electric Face Cleanser', 49.99, ['skincare', 'electric', 'cleansing']),
        ('Eyeshadow Palette 24', 34.99, ['makeup', 'eyes', 'palette']),
        ('Collagen Face Mask', 22.99, ['mask', 'collagen', 'skincare']),
        ('Perfume Floral Essence', 59.99, ['perfume', 'fragrance', 'floral']),
    ],
    'Toys': [
        ('LEGO Architecture Set', 69.99, ['lego', 'building', 'creative']),
        ('Remote Control Car', 44.99, ['rc', 'car', 'kids']),
        ('Educational Science Kit', 34.99, ['science', 'educational', 'kids']),
        ('Wooden Puzzle 500pc', 24.99, ['puzzle', 'wooden', 'family']),
        ('Drone Mini Beginner', 79.99, ['drone', 'flying', 'hobby']),
        ('Board Game Strategy', 29.99, ['board-game', 'family', 'strategy']),
        ('Art & Craft Supplies', 19.99, ['art', 'creative', 'kids']),
        ('Stuffed Animal Bear', 17.99, ['plush', 'stuffed', 'cute']),
    ],
    'Grocery': [
        ('Organic Green Tea 100g', 12.99, ['tea', 'organic', 'healthy']),
        ('Almond Butter Natural', 14.99, ['nuts', 'protein', 'spread']),
        ('Quinoa Grain 1kg', 11.99, ['grain', 'protein', 'healthy']),
        ('Dark Chocolate 85%', 6.99, ['chocolate', 'dark', 'snack']),
        ('Coconut Oil Virgin', 13.99, ['oil', 'coconut', 'cooking']),
        ('Honey Raw Organic', 15.99, ['honey', 'organic', 'natural']),
        ('Mixed Nuts Premium', 18.99, ['nuts', 'snack', 'healthy']),
        ('Whey Protein Chocolate', 39.99, ['protein', 'fitness', 'supplement']),
    ],
}


def seed_database(db, User, Category, Product, Order, OrderItem, CustomerBehavior):
    """Seed the database with sample data"""
    print("🌱 Seeding database...")

    # Create categories
    category_map = {}
    for name, desc in CATEGORIES:
        cat = Category(name=name, description=desc)
        db.session.add(cat)
        db.session.flush()
        category_map[name] = cat
        print(f"  ✅ Category: {name}")

    # Create products
    all_products = []
    for cat_name, items in PRODUCTS.items():
        cat = category_map[cat_name]
        for prod_name, price, tags in items:
            p = Product(
                name=prod_name,
                description=fake.sentence(nb_words=15),
                price=price,
                category_id=cat.id,
                stock=random.randint(10, 200),
                rating=round(random.uniform(3.0, 5.0), 1),
                rating_count=random.randint(5, 500),
                tags=','.join(tags)
            )
            db.session.add(p)
            all_products.append(p)

    db.session.flush()
    print(f"  ✅ Created {len(all_products)} products")

    # Create admin user
    admin_hash = bcrypt.generate_password_hash('admin123').decode('utf-8')
    admin = User(
        username='admin',
        email='admin@shop.com',
        password_hash=admin_hash,
        age=30,
        gender='Other',
        location='New York'
    )
    db.session.add(admin)

    # Create sample users
    users = [admin]
    locations = ['New York', 'London', 'Paris', 'Tokyo', 'Sydney', 'Toronto', 'Berlin', 'Mumbai']
    for i in range(29):
        pw = bcrypt.generate_password_hash('password123').decode('utf-8')
        u = User(
            username=fake.user_name() + str(i),
            email=fake.unique.email(),
            password_hash=pw,
            age=random.randint(18, 65),
            gender=random.choice(['Male', 'Female', 'Other']),
            location=random.choice(locations)
        )
        db.session.add(u)
        users.append(u)

    db.session.flush()
    print(f"  ✅ Created {len(users)} users")

    # Create orders and behaviors
    actions = ['view', 'click', 'wishlist', 'add_to_cart', 'purchase']
    action_weights = [0.40, 0.25, 0.15, 0.12, 0.08]

    for user in users:
        n_behaviors = random.randint(20, 80)
        prods = random.sample(all_products, min(n_behaviors, len(all_products)))

        for p in prods:
            action = random.choices(actions, weights=action_weights)[0]
            days_ago = random.randint(0, 90)
            b = CustomerBehavior(
                user_id=user.id,
                product_id=p.id,
                action=action,
                rating=round(random.uniform(3.0, 5.0), 1) if random.random() > 0.6 else None,
                timestamp=datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23)),
                session_id=fake.uuid4()
            )
            db.session.add(b)

        # Create 2-5 orders per user
        for _ in range(random.randint(2, 5)):
            order_prods = random.sample(all_products, random.randint(1, 4))
            total = sum(p.price * random.randint(1, 3) for p in order_prods)
            days_ago = random.randint(0, 90)
            order = Order(
                user_id=user.id,
                total_amount=round(total, 2),
                status=random.choice(['completed', 'completed', 'completed', 'pending', 'shipped']),
                created_at=datetime.utcnow() - timedelta(days=days_ago)
            )
            db.session.add(order)
            db.session.flush()

            for p in order_prods:
                qty = random.randint(1, 3)
                item = OrderItem(
                    order_id=order.id,
                    product_id=p.id,
                    quantity=qty,
                    price=p.price
                )
                db.session.add(item)

    db.session.commit()
    print("  ✅ Created orders and behaviors")
    print("✨ Database seeded successfully!")
    print("\n🔑 Login credentials:")
    print("   Admin: admin@shop.com / admin123")
    print("   User:  (any seeded user) / password123")
