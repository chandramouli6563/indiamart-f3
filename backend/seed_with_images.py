import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from models import User, Category, Product, Banner, UserRole
from auth import get_password_hash
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def seed_database():
    """Seed database with products that have actual images"""
    
    # Connect to MongoDB Atlas
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    print("🔄 Clearing existing data...")
    await db.users.delete_many({})
    await db.categories.delete_many({})
    await db.products.delete_many({})
    await db.banners.delete_many({})
    await db.carts.delete_many({})
    await db.wishlists.delete_many({})
    await db.orders.delete_many({})
    await db.reviews.delete_many({})
    await db.chats.delete_many({})
    await db.addresses.delete_many({})
    
    print("👥 Creating users...")
    # Create users
    buyer_user = User(
        name="John Buyer",
        email="buyer@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.BUYER,
        phone="9876543210"
    )
    
    seller_user = User(
        name="Ramesh Electronics",
        email="seller@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.SELLER,
        phone="+91 9876543210"
    )
    
    seller_user2 = User(
        name="Kumar Fashion Hub",
        email="seller2@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.SELLER,
        phone="+91 9876543220"
    )
    
    await db.users.insert_one(buyer_user.dict())
    await db.users.insert_one(seller_user.dict())
    await db.users.insert_one(seller_user2.dict())
    
    print("📁 Creating categories with unique icons...")
    # Create categories with unique icons
    categories = [
        Category(name="Electronics", slug="electronics", icon="flash"),
        Category(name="Fashion", slug="fashion", icon="shirt"),
        Category(name="Home & Kitchen", slug="home-kitchen", icon="home"),
        Category(name="Automotive", slug="automotive", icon="car"),
        Category(name="Industrial", slug="industrial", icon="construct"),
    ]
    
    for cat in categories:
        await db.categories.insert_one(cat.dict())
    
    print("📦 Creating products with images from Unsplash...")
    # Create products with actual images from Unsplash
    products = [
        Product(
            title="Premium Wireless Headphones",
            slug="premium-wireless-headphones",
            description="High-quality wireless headphones with noise cancellation and superior sound quality.",
            images=["https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&h=800&fit=crop"],
            price=2999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,  # Electronics
            seller_id=seller_user.id,
            seller_name="Ramesh Electronics",
            seller_phone="+91 9876543210",
            seller_email="seller@test.com",
            specs={"Brand": "TechAudio", "Color": "Black", "Battery Life": "30 hours"},
            tags=["headphones", "wireless", "audio", "electronics"],
            stock=50,
            rating=4.5,
            review_count=25
        ),
        Product(
            title="Samsung Smart TV 43 Inch",
            slug="samsung-smart-tv-43-inch",
            description="Full HD Smart LED TV with built-in streaming apps and crystal clear display.",
            images=["https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=800&h=800&fit=crop"],
            price=34999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,  # Electronics
            seller_id=seller_user.id,
            seller_name="Ramesh Electronics",
            seller_phone="+91 9876543210",
            seller_email="seller@test.com",
            specs={"Screen Size": "43 inches", "Resolution": "1920x1080", "Smart": "Yes"},
            tags=["tv", "smart tv", "led", "electronics"],
            stock=20,
            rating=4.2,
            review_count=15
        ),
        Product(
            title="Men's Casual T-Shirt",
            slug="mens-casual-t-shirt",
            description="Comfortable 100% cotton t-shirt for everyday wear. Available in multiple colors.",
            images=["https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800&h=800&fit=crop"],
            price=499.00,
            moq=5,
            unit="piece",
            category_id=categories[1].id,  # Fashion
            seller_id=seller_user2.id,
            seller_name="Kumar Fashion Hub",
            seller_phone="+91 9876543220",
            seller_email="seller2@test.com",
            specs={"Material": "100% Cotton", "Fit": "Regular", "Care": "Machine Wash"},
            tags=["tshirt", "clothing", "men", "fashion"],
            stock=200,
            rating=4.0,
            review_count=50
        ),
        Product(
            title="Stainless Steel Cookware Set",
            slug="stainless-steel-cookware-set",
            description="Premium 5-piece stainless steel cookware set with heat-resistant handles.",
            images=["https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800&h=800&fit=crop"],
            price=3999.00,
            moq=1,
            unit="set",
            category_id=categories[2].id,  # Home & Kitchen
            seller_id=seller_user.id,
            seller_name="Ramesh Electronics",
            seller_phone="+91 9876543210",
            seller_email="seller@test.com",
            specs={"Material": "Stainless Steel", "Pieces": "5", "Dishwasher Safe": "Yes"},
            tags=["cookware", "kitchen", "steel", "cooking"],
            stock=30,
            rating=4.7,
            review_count=40
        ),
        Product(
            title="Car Floor Mats Set",
            slug="car-floor-mats-set",
            description="Universal fit car floor mats. Waterproof, durable and easy to clean.",
            images=["https://images.unsplash.com/photo-1449965408869-eaa3f722e40d?w=800&h=800&fit=crop"],
            price=799.00,
            moq=1,
            unit="set",
            category_id=categories[3].id,  # Automotive
            seller_id=seller_user2.id,
            seller_name="Kumar Fashion Hub",
            seller_phone="+91 9876543220",
            seller_email="seller2@test.com",
            specs={"Material": "Rubber", "Color": "Black", "Universal": "Yes"},
            tags=["car", "mats", "automotive", "accessories"],
            stock=100,
            rating=4.3,
            review_count=30
        ),
        Product(
            title="Industrial Safety Helmet",
            slug="industrial-safety-helmet",
            description="Heavy-duty safety helmet for industrial use. Meets all safety standards.",
            images=["https://images.unsplash.com/photo-1577741314755-048d8525d31e?w=800&h=800&fit=crop"],
            price=599.00,
            moq=10,
            unit="piece",
            category_id=categories[4].id,  # Industrial
            seller_id=seller_user.id,
            seller_name="Ramesh Electronics",
            seller_phone="+91 9876543210",
            seller_email="seller@test.com",
            specs={"Material": "ABS Plastic", "Adjustable": "Yes", "Standard": "IS 2925"},
            tags=["safety", "helmet", "industrial", "ppe"],
            stock=500,
            rating=4.6,
            review_count=100
        ),
        Product(
            title="Wireless Bluetooth Speaker",
            slug="wireless-bluetooth-speaker",
            description="Portable Bluetooth speaker with 360° sound and long battery life.",
            images=["https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=800&h=800&fit=crop"],
            price=1999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,  # Electronics
            seller_id=seller_user.id,
            seller_name="Ramesh Electronics",
            seller_phone="+91 9876543210",
            seller_email="seller@test.com",
            specs={"Battery Life": "12 hours", "Waterproof": "IPX7", "Bluetooth": "5.0"},
            tags=["speaker", "bluetooth", "audio", "portable"],
            stock=75,
            rating=4.4,
            review_count=35
        ),
        Product(
            title="Women's Running Shoes",
            slug="womens-running-shoes",
            description="Lightweight running shoes with cushioned sole for maximum comfort.",
            images=["https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&h=800&fit=crop"],
            price=2499.00,
            moq=2,
            unit="pair",
            category_id=categories[1].id,  # Fashion
            seller_id=seller_user2.id,
            seller_name="Kumar Fashion Hub",
            seller_phone="+91 9876543220",
            seller_email="seller2@test.com",
            specs={"Type": "Running", "Material": "Mesh", "Sole": "EVA"},
            tags=["shoes", "running", "sports", "fashion"],
            stock=150,
            rating=4.6,
            review_count=68
        ),
    ]
    
    for product in products:
        await db.products.insert_one(product.dict())
    
    print("🎨 Creating banners with images...")
    # Create banners
    banners = [
        Banner(
            title="Premium Electronics",
            subtitle="Wholesale Tech Components & Devices",
            image="https://images.unsplash.com/photo-1603732551681-2e91159b9dc2?w=1200&h=400&fit=crop",
            link_type="category",
            link_id=categories[0].id,
            is_active=True,
            order=0
        ),
        Banner(
            title="Fashion Collection",
            subtitle="Latest Trends in Clothing & Accessories",
            image="https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=1200&h=400&fit=crop",
            link_type="category",
            link_id=categories[1].id,
            is_active=True,
            order=1
        ),
        Banner(
            title="Home & Kitchen Essentials",
            subtitle="Quality Products for Your Home",
            image="https://images.unsplash.com/photo-1556911220-bff31c812dba?w=1200&h=400&fit=crop",
            link_type="category",
            link_id=categories[2].id,
            is_active=True,
            order=2
        ),
    ]
    
    for banner in banners:
        await db.banners.insert_one(banner.dict())
    
    # Get counts
    user_count = await db.users.count_documents({})
    category_count = await db.categories.count_documents({})
    product_count = await db.products.count_documents({})
    banner_count = await db.banners.count_documents({})
    
    print(f"\n✅ Database seeded successfully!")
    print(f"   Users: {user_count}")
    print(f"   Categories: {category_count} (with unique icons)")
    print(f"   Products: {product_count} (with images)")
    print(f"   Banners: {banner_count}")
    print(f"\n🔐 Test Credentials:")
    print(f"   Buyer: buyer@test.com / password123")
    print(f"   Seller: seller@test.com / password123")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
