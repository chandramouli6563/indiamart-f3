"""
Enhanced seed script for IndiaMART marketplace with more data
- 20 categories
- 40 products with external image URLs
- 8 banners
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from pathlib import Path
from models import (
    User, Category, Product, Banner, UserRole
)
from auth import get_password_hash

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def seed_enhanced_data():
    # Connect to MongoDB
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    print("🔄 Starting enhanced data seeding...")
    
    # Clear existing data
    print("🗑️  Clearing existing data...")
    await db.users.delete_many({})
    await db.categories.delete_many({})
    await db.products.delete_many({})
    await db.carts.delete_many({})
    await db.wishlists.delete_many({})
    await db.orders.delete_many({})
    await db.reviews.delete_many({})
    await db.chats.delete_many({})
    await db.banners.delete_many({})
    await db.addresses.delete_many({})
    
    # Create users
    print("👥 Creating users...")
    buyer_user = User(
        name="John Buyer",
        email="buyer@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.BUYER,
        phone="9876543210"
    )
    
    seller_user1 = User(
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
    
    seller_user3 = User(
        name="Mumbai Industrial Supplies",
        email="seller3@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.SELLER,
        phone="+91 9876543230"
    )
    
    seller_user4 = User(
        name="Delhi Automotive Parts",
        email="seller4@test.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.SELLER,
        phone="+91 9876543240"
    )
    
    await db.users.insert_one(buyer_user.dict())
    await db.users.insert_one(seller_user1.dict())
    await db.users.insert_one(seller_user2.dict())
    await db.users.insert_one(seller_user3.dict())
    await db.users.insert_one(seller_user4.dict())
    
    # Create 20 categories
    print("📂 Creating 20 categories...")
    categories = [
        Category(name="Electronics", slug="electronics"),
        Category(name="Fashion & Apparel", slug="fashion-apparel"),
        Category(name="Home & Kitchen", slug="home-kitchen"),
        Category(name="Automotive Parts", slug="automotive-parts"),
        Category(name="Industrial Equipment", slug="industrial-equipment"),
        Category(name="Agriculture & Farming", slug="agriculture-farming"),
        Category(name="Building Materials", slug="building-materials"),
        Category(name="Chemicals & Supplies", slug="chemicals-supplies"),
        Category(name="Food & Beverages", slug="food-beverages"),
        Category(name="Healthcare & Medical", slug="healthcare-medical"),
        Category(name="Office Supplies", slug="office-supplies"),
        Category(name="Packaging Materials", slug="packaging-materials"),
        Category(name="Sports & Fitness", slug="sports-fitness"),
        Category(name="Textile & Fabrics", slug="textile-fabrics"),
        Category(name="Tools & Hardware", slug="tools-hardware"),
        Category(name="Toys & Games", slug="toys-games"),
        Category(name="Beauty & Personal Care", slug="beauty-personal-care"),
        Category(name="Furniture & Decor", slug="furniture-decor"),
        Category(name="Jewelry & Accessories", slug="jewelry-accessories"),
        Category(name="Pet Supplies", slug="pet-supplies"),
    ]
    
    for cat in categories:
        await db.categories.insert_one(cat.dict())
    
    # Create 40 products with external image URLs
    print("📦 Creating 40 products with external image URLs...")
    products = [
        # Electronics (10 products)
        Product(
            title="Samsung 4K Smart TV 55 Inch",
            slug="samsung-4k-smart-tv-55",
            description="Ultra HD 4K Smart LED TV with HDR10+ and built-in streaming apps.",
            images=["https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=800"],
            price=45999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Screen Size": "55 inches", "Resolution": "3840x2160", "Smart": "Yes"},
            tags=["tv", "smart tv", "4k", "samsung"],
            stock=15,
            rating=4.5,
            review_count=32
        ),
        Product(
            title="Apple iPhone 15 Pro Max",
            slug="apple-iphone-15-pro-max",
            description="Latest iPhone with A17 Pro chip, titanium design, and advanced camera system.",
            images=["https://images.unsplash.com/photo-1592286927505-38ff6ec19120?w=800"],
            price=134900.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Storage": "256GB", "RAM": "8GB", "Display": "6.7 inch"},
            tags=["iphone", "smartphone", "apple", "5g"],
            stock=25,
            rating=4.8,
            review_count=156
        ),
        Product(
            title="Sony WH-1000XM5 Headphones",
            slug="sony-wh-1000xm5-headphones",
            description="Industry-leading noise canceling wireless headphones with 30-hour battery life.",
            images=["https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800"],
            price=29990.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Type": "Over-Ear", "Battery": "30 hours", "Connectivity": "Bluetooth 5.2"},
            tags=["headphones", "wireless", "noise-canceling", "sony"],
            stock=40,
            rating=4.7,
            review_count=89
        ),
        Product(
            title="Dell XPS 15 Laptop",
            slug="dell-xps-15-laptop",
            description="High-performance laptop with Intel i7, 16GB RAM, 512GB SSD.",
            images=["https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=800"],
            price=124999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Processor": "Intel i7-13th Gen", "RAM": "16GB", "Storage": "512GB SSD"},
            tags=["laptop", "dell", "gaming", "workstation"],
            stock=12,
            rating=4.6,
            review_count=67
        ),
        Product(
            title="Canon EOS R6 Camera",
            slug="canon-eos-r6-camera",
            description="Full-frame mirrorless camera with 20MP sensor and 4K video.",
            images=["https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=800"],
            price=189999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Sensor": "20MP Full-Frame", "Video": "4K 60fps", "ISO": "100-102400"},
            tags=["camera", "mirrorless", "canon", "photography"],
            stock=8,
            rating=4.9,
            review_count=43
        ),
        Product(
            title="Apple Watch Series 9",
            slug="apple-watch-series-9",
            description="Advanced health and fitness smartwatch with always-on display.",
            images=["https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=800"],
            price=41900.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Display": "1.9 inch OLED", "Battery": "18 hours", "Water Resistant": "50m"},
            tags=["smartwatch", "apple", "fitness", "health"],
            stock=30,
            rating=4.7,
            review_count=112
        ),
        Product(
            title="JBL Flip 6 Bluetooth Speaker",
            slug="jbl-flip-6-bluetooth-speaker",
            description="Portable waterproof speaker with powerful sound and 12-hour battery.",
            images=["https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=800"],
            price=11999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Battery": "12 hours", "Waterproof": "IP67", "Power": "30W"},
            tags=["speaker", "bluetooth", "jbl", "portable"],
            stock=55,
            rating=4.5,
            review_count=78
        ),
        Product(
            title="Samsung Galaxy Tab S9",
            slug="samsung-galaxy-tab-s9",
            description="Premium Android tablet with S Pen and DeX mode.",
            images=["https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800"],
            price=74999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Display": "11 inch", "Storage": "256GB", "RAM": "8GB"},
            tags=["tablet", "samsung", "android", "s-pen"],
            stock=18,
            rating=4.6,
            review_count=54
        ),
        Product(
            title="LG Refrigerator 260L",
            slug="lg-refrigerator-260l",
            description="Energy-efficient double door refrigerator with smart inverter compressor.",
            images=["https://images.unsplash.com/photo-1571175443880-49e1d25b2bc5?w=800"],
            price=28999.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Capacity": "260L", "Type": "Double Door", "Star Rating": "4 Star"},
            tags=["refrigerator", "lg", "appliance", "cooling"],
            stock=10,
            rating=4.4,
            review_count=34
        ),
        Product(
            title="Dyson V15 Vacuum Cleaner",
            slug="dyson-v15-vacuum-cleaner",
            description="Cordless vacuum with laser detection and HEPA filtration.",
            images=["https://images.unsplash.com/photo-1558317374-067fb5f30001?w=800"],
            price=54900.00,
            moq=1,
            unit="piece",
            category_id=categories[0].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Type": "Cordless", "Battery": "60 min", "Filtration": "HEPA"},
            tags=["vacuum", "dyson", "cleaning", "cordless"],
            stock=22,
            rating=4.8,
            review_count=91
        ),
        
        # Fashion & Apparel (8 products)
        Product(
            title="Men's Formal Shirt - White",
            slug="mens-formal-shirt-white",
            description="Premium cotton formal shirt perfect for office wear.",
            images=["https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=800"],
            price=799.00,
            moq=10,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "100% Cotton", "Fit": "Slim Fit", "Collar": "Spread"},
            tags=["shirt", "formal", "men", "white"],
            stock=500,
            rating=4.3,
            review_count=145
        ),
        Product(
            title="Women's Designer Saree",
            slug="womens-designer-saree",
            description="Elegant silk saree with embroidery work for special occasions.",
            images=["https://images.unsplash.com/photo-1583391733981-641c192b4cec?w=800"],
            price=2499.00,
            moq=5,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Silk", "Length": "6.3 meters", "Blouse": "Included"},
            tags=["saree", "ethnic", "women", "designer"],
            stock=150,
            rating=4.6,
            review_count=87
        ),
        Product(
            title="Men's Denim Jeans",
            slug="mens-denim-jeans",
            description="Comfortable stretchable denim jeans in classic blue.",
            images=["https://images.unsplash.com/photo-1542272604-787c3835535d?w=800"],
            price=1299.00,
            moq=20,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Denim", "Fit": "Regular", "Stretchable": "Yes"},
            tags=["jeans", "denim", "men", "casual"],
            stock=300,
            rating=4.2,
            review_count=203
        ),
        Product(
            title="Women's Kurti Set",
            slug="womens-kurti-set",
            description="Comfortable cotton kurti with palazzo set for daily wear.",
            images=["https://images.unsplash.com/photo-1594633313593-bab3825d0caf?w=800"],
            price=899.00,
            moq=15,
            unit="set",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Cotton", "Type": "Kurti with Palazzo", "Sizes": "S-XXL"},
            tags=["kurti", "ethnic", "women", "cotton"],
            stock=400,
            rating=4.4,
            review_count=167
        ),
        Product(
            title="Men's Leather Jacket",
            slug="mens-leather-jacket",
            description="Genuine leather jacket with modern design.",
            images=["https://images.unsplash.com/photo-1551028719-00167b16eac5?w=800"],
            price=4999.00,
            moq=5,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Genuine Leather", "Fit": "Regular", "Color": "Black"},
            tags=["jacket", "leather", "men", "winter"],
            stock=80,
            rating=4.7,
            review_count=56
        ),
        Product(
            title="Kids School Uniform",
            slug="kids-school-uniform",
            description="Complete school uniform set for children.",
            images=["https://images.unsplash.com/photo-1503944583220-79d8926ad5e2?w=800"],
            price=599.00,
            moq=50,
            unit="set",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Polyester Cotton", "Sizes": "2-14 years", "Set": "Shirt+Pant+Tie"},
            tags=["uniform", "kids", "school", "children"],
            stock=1000,
            rating=4.1,
            review_count=234
        ),
        Product(
            title="Women's Sports Leggings",
            slug="womens-sports-leggings",
            description="High-waist stretchable leggings for workout and yoga.",
            images=["https://images.unsplash.com/photo-1506629082955-511b1aa562c8?w=800"],
            price=499.00,
            moq=30,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Spandex", "Type": "High Waist", "Stretchable": "Yes"},
            tags=["leggings", "sports", "women", "yoga"],
            stock=600,
            rating=4.5,
            review_count=312
        ),
        Product(
            title="Men's Winter Sweater",
            slug="mens-winter-sweater",
            description="Warm woolen sweater for winter season.",
            images=["https://images.unsplash.com/photo-1620799140188-3b2a02fd9a77?w=800"],
            price=1199.00,
            moq=25,
            unit="piece",
            category_id=categories[1].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Material": "Wool Blend", "Type": "Pullover", "Neck": "Round Neck"},
            tags=["sweater", "winter", "men", "woolen"],
            stock=250,
            rating=4.3,
            review_count=98
        ),
        
        # Home & Kitchen (5 products)
        Product(
            title="Non-Stick Cookware Set 7 Pieces",
            slug="non-stick-cookware-set-7",
            description="Complete non-stick cookware set for modern kitchens.",
            images=["https://images.unsplash.com/photo-1584990347449-39dfa0d0ca80?w=800"],
            price=3499.00,
            moq=1,
            unit="set",
            category_id=categories[2].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Material": "Aluminum", "Coating": "Non-Stick", "Pieces": "7"},
            tags=["cookware", "kitchen", "non-stick", "cooking"],
            stock=45,
            rating=4.4,
            review_count=78
        ),
        Product(
            title="Pressure Cooker 5 Litre",
            slug="pressure-cooker-5-litre",
            description="Stainless steel pressure cooker with safety features.",
            images=["https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=800"],
            price=1799.00,
            moq=10,
            unit="piece",
            category_id=categories[2].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Capacity": "5 Litre", "Material": "Stainless Steel", "Safety": "ISI Certified"},
            tags=["pressure-cooker", "kitchen", "cooking", "steel"],
            stock=120,
            rating=4.6,
            review_count=156
        ),
        Product(
            title="Dinner Set 24 Pieces",
            slug="dinner-set-24-pieces",
            description="Elegant porcelain dinner set for family dining.",
            images=["https://images.unsplash.com/photo-1578500494198-246f612d3b3d?w=800"],
            price=2999.00,
            moq=5,
            unit="set",
            category_id=categories[2].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Material": "Porcelain", "Pieces": "24", "Microwave Safe": "Yes"},
            tags=["dinner-set", "kitchen", "porcelain", "dining"],
            stock=65,
            rating=4.5,
            review_count=89
        ),
        Product(
            title="Water Purifier RO+UV",
            slug="water-purifier-ro-uv",
            description="Advanced water purifier with RO+UV technology.",
            images=["https://images.unsplash.com/photo-1563729784474-d77dbb933a9e?w=800"],
            price=12999.00,
            moq=1,
            unit="piece",
            category_id=categories[2].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Technology": "RO+UV+TDS", "Capacity": "8 Litre", "Stages": "7 Stage"},
            tags=["water-purifier", "ro", "kitchen", "health"],
            stock=35,
            rating=4.7,
            review_count=112
        ),
        Product(
            title="Mixer Grinder 750W",
            slug="mixer-grinder-750w",
            description="Powerful mixer grinder with 3 jars for versatile grinding.",
            images=["https://images.unsplash.com/photo-1570222094114-d054a817e56b?w=800"],
            price=3299.00,
            moq=10,
            unit="piece",
            category_id=categories[2].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Power": "750W", "Jars": "3", "Speed": "3 Speed + Pulse"},
            tags=["mixer", "grinder", "kitchen", "appliance"],
            stock=90,
            rating=4.3,
            review_count=143
        ),
        
        # Automotive Parts (5 products)
        Product(
            title="Car LED Headlight Bulbs",
            slug="car-led-headlight-bulbs",
            description="High-brightness LED headlight bulbs for all cars.",
            images=["https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=800"],
            price=1499.00,
            moq=50,
            unit="pair",
            category_id=categories[3].id,
            seller_id=seller_user4.id,
            seller_name=seller_user4.name,
            seller_phone=seller_user4.phone,
            seller_email=seller_user4.email,
            specs={"Power": "60W", "Brightness": "6000K", "Life": "50000 hours"},
            tags=["led", "headlight", "car", "automotive"],
            stock=500,
            rating=4.4,
            review_count=234
        ),
        Product(
            title="Brake Pads Set",
            slug="brake-pads-set",
            description="High-quality brake pads for smooth and safe braking.",
            images=["https://images.unsplash.com/photo-1486262715619-67b85e0b08d3?w=800"],
            price=899.00,
            moq=100,
            unit="set",
            category_id=categories[3].id,
            seller_id=seller_user4.id,
            seller_name=seller_user4.name,
            seller_phone=seller_user4.phone,
            seller_email=seller_user4.email,
            specs={"Material": "Ceramic", "Compatibility": "Universal", "Warranty": "1 Year"},
            tags=["brake", "pads", "car", "safety"],
            stock=800,
            rating=4.6,
            review_count=345
        ),
        Product(
            title="Car Air Filter",
            slug="car-air-filter",
            description="High-efficiency air filter for better engine performance.",
            images=["https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=800"],
            price=399.00,
            moq=200,
            unit="piece",
            category_id=categories[3].id,
            seller_id=seller_user4.id,
            seller_name=seller_user4.name,
            seller_phone=seller_user4.phone,
            seller_email=seller_user4.email,
            specs={"Type": "HEPA", "Efficiency": "99%", "Compatibility": "Most Cars"},
            tags=["filter", "air", "car", "engine"],
            stock=1500,
            rating=4.3,
            review_count=567
        ),
        Product(
            title="Engine Oil 5W-30",
            slug="engine-oil-5w-30",
            description="Synthetic engine oil for superior engine protection.",
            images=["https://images.unsplash.com/photo-1581540222194-0def2dda95b8?w=800"],
            price=1299.00,
            moq=50,
            unit="litre",
            category_id=categories[3].id,
            seller_id=seller_user4.id,
            seller_name=seller_user4.name,
            seller_phone=seller_user4.phone,
            seller_email=seller_user4.email,
            specs={"Grade": "5W-30", "Type": "Fully Synthetic", "Volume": "5 Litre"},
            tags=["oil", "engine", "car", "maintenance"],
            stock=600,
            rating=4.7,
            review_count=289
        ),
        Product(
            title="Car Battery 12V 45Ah",
            slug="car-battery-12v-45ah",
            description="Maintenance-free car battery with long life.",
            images=["https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800"],
            price=4999.00,
            moq=20,
            unit="piece",
            category_id=categories[3].id,
            seller_id=seller_user4.id,
            seller_name=seller_user4.name,
            seller_phone=seller_user4.phone,
            seller_email=seller_user4.email,
            specs={"Voltage": "12V", "Capacity": "45Ah", "Type": "Maintenance Free"},
            tags=["battery", "car", "automotive", "power"],
            stock=150,
            rating=4.5,
            review_count=178
        ),
        
        # Industrial Equipment (5 products)
        Product(
            title="Industrial Safety Helmet",
            slug="industrial-safety-helmet",
            description="Heavy-duty safety helmet meeting international standards.",
            images=["https://images.unsplash.com/photo-1590642916589-592bca10dfbf?w=800"],
            price=599.00,
            moq=100,
            unit="piece",
            category_id=categories[4].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Material": "ABS Plastic", "Standard": "IS 2925", "Adjustable": "Yes"},
            tags=["safety", "helmet", "industrial", "ppe"],
            stock=2000,
            rating=4.6,
            review_count=456
        ),
        Product(
            title="Industrial Hand Gloves",
            slug="industrial-hand-gloves",
            description="Cut-resistant industrial gloves for worker safety.",
            images=["https://images.unsplash.com/photo-1584464491033-06628f3a6b7b?w=800"],
            price=199.00,
            moq=500,
            unit="pair",
            category_id=categories[4].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Material": "Latex Coated", "Size": "L", "Cut Resistant": "Level 5"},
            tags=["gloves", "safety", "industrial", "ppe"],
            stock=5000,
            rating=4.4,
            review_count=789
        ),
        Product(
            title="Electric Welding Machine",
            slug="electric-welding-machine",
            description="Professional arc welding machine for industrial use.",
            images=["https://images.unsplash.com/photo-1504917595217-d4dc5ebe6122?w=800"],
            price=12999.00,
            moq=5,
            unit="piece",
            category_id=categories[4].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Type": "Arc Welding", "Current": "20-250A", "Power": "220V"},
            tags=["welding", "machine", "industrial", "tool"],
            stock=40,
            rating=4.7,
            review_count=123
        ),
        Product(
            title="Industrial Air Compressor",
            slug="industrial-air-compressor",
            description="Heavy-duty air compressor for workshop and factory.",
            images=["https://images.unsplash.com/photo-1581092160562-40aa08e78837?w=800"],
            price=45999.00,
            moq=2,
            unit="piece",
            category_id=categories[4].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Capacity": "50 Litre", "Pressure": "8 Bar", "Power": "3 HP"},
            tags=["compressor", "air", "industrial", "equipment"],
            stock=25,
            rating=4.8,
            review_count=67
        ),
        Product(
            title="Industrial Drill Machine",
            slug="industrial-drill-machine",
            description="High-power drill machine for heavy-duty drilling.",
            images=["https://images.unsplash.com/photo-1572981779307-38b8cabb2407?w=800"],
            price=8999.00,
            moq=10,
            unit="piece",
            category_id=categories[4].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Power": "2000W", "Chuck Size": "13mm", "Speed": "0-3000 RPM"},
            tags=["drill", "machine", "industrial", "tool"],
            stock=75,
            rating=4.5,
            review_count=98
        ),
        
        # Remaining categories (7 products - 1 each + 2 more)
        Product(
            title="Organic Wheat Seeds",
            slug="organic-wheat-seeds",
            description="High-yield organic wheat seeds for farming.",
            images=["https://images.unsplash.com/photo-1574943320219-553eb213f72d?w=800"],
            price=2499.00,
            moq=100,
            unit="kg",
            category_id=categories[5].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Type": "Organic", "Yield": "High", "Germination": "85%"},
            tags=["seeds", "wheat", "agriculture", "organic"],
            stock=10000,
            rating=4.6,
            review_count=234
        ),
        Product(
            title="Cement 50kg Bags",
            slug="cement-50kg-bags",
            description="High-grade OPC cement for construction.",
            images=["https://images.unsplash.com/photo-1513828583688-c52646db42da?w=800"],
            price=399.00,
            moq=500,
            unit="bag",
            category_id=categories[6].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Type": "OPC 53 Grade", "Weight": "50 kg", "Standard": "IS 12269"},
            tags=["cement", "construction", "building", "material"],
            stock=20000,
            rating=4.4,
            review_count=567
        ),
        Product(
            title="Industrial Cleaning Chemical",
            slug="industrial-cleaning-chemical",
            description="Multi-purpose industrial cleaning solution.",
            images=["https://images.unsplash.com/photo-1585421514738-01798e348b17?w=800"],
            price=899.00,
            moq=50,
            unit="litre",
            category_id=categories[7].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Type": "Alkaline", "Concentration": "High", "Volume": "5 Litre"},
            tags=["chemical", "cleaning", "industrial", "solution"],
            stock=800,
            rating=4.5,
            review_count=145
        ),
        Product(
            title="Organic Tea Leaves Premium",
            slug="organic-tea-leaves-premium",
            description="Premium quality organic tea leaves from Darjeeling.",
            images=["https://images.unsplash.com/photo-1563822249548-9a72b6d9c48f?w=800"],
            price=599.00,
            moq=100,
            unit="kg",
            category_id=categories[8].id,
            seller_id=seller_user2.id,
            seller_name=seller_user2.name,
            seller_phone=seller_user2.phone,
            seller_email=seller_user2.email,
            specs={"Type": "Black Tea", "Origin": "Darjeeling", "Organic": "Yes"},
            tags=["tea", "organic", "beverage", "food"],
            stock=5000,
            rating=4.7,
            review_count=678
        ),
        Product(
            title="Surgical Face Masks",
            slug="surgical-face-masks",
            description="3-layer disposable surgical face masks for healthcare.",
            images=["https://images.unsplash.com/photo-1584634731339-252c581abfc5?w=800"],
            price=299.00,
            moq=1000,
            unit="box",
            category_id=categories[9].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Layers": "3", "Type": "Disposable", "Quantity": "50 pcs"},
            tags=["mask", "surgical", "healthcare", "ppe"],
            stock=15000,
            rating=4.3,
            review_count=1234
        ),
        Product(
            title="Office Chair Ergonomic",
            slug="office-chair-ergonomic",
            description="Comfortable ergonomic office chair with lumbar support.",
            images=["https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=800"],
            price=8999.00,
            moq=10,
            unit="piece",
            category_id=categories[10].id,
            seller_id=seller_user1.id,
            seller_name=seller_user1.name,
            seller_phone=seller_user1.phone,
            seller_email=seller_user1.email,
            specs={"Type": "Ergonomic", "Adjustable": "Yes", "Material": "Mesh"},
            tags=["chair", "office", "furniture", "ergonomic"],
            stock=120,
            rating=4.6,
            review_count=234
        ),
        Product(
            title="Corrugated Boxes Bulk",
            slug="corrugated-boxes-bulk",
            description="Strong corrugated packaging boxes for shipping.",
            images=["https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800"],
            price=15.00,
            moq=5000,
            unit="piece",
            category_id=categories[11].id,
            seller_id=seller_user3.id,
            seller_name=seller_user3.name,
            seller_phone=seller_user3.phone,
            seller_email=seller_user3.email,
            specs={"Size": "12x10x8 inch", "Ply": "5 Ply", "Material": "Corrugated"},
            tags=["box", "packaging", "corrugated", "shipping"],
            stock=50000,
            rating=4.4,
            review_count=890
        ),
    ]
    
    for product in products:
        await db.products.insert_one(product.dict())
    
    # Create 8 banners
    print("🎨 Creating 8 banners with professional images...")
    banners = [
        Banner(
            title="Premium Electronics Sale",
            subtitle="Up to 40% Off on Latest Gadgets",
            image="https://images.unsplash.com/photo-1603732551681-2e91159b9dc2?w=1200",
            link_type="category",
            link_id=categories[0].id,
            is_active=True,
            order=0
        ),
        Banner(
            title="Fashion Wholesale Deals",
            subtitle="Bulk Orders - Best Prices Guaranteed",
            image="https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=1200",
            link_type="category",
            link_id=categories[1].id,
            is_active=True,
            order=1
        ),
        Banner(
            title="Industrial Equipment",
            subtitle="Heavy-Duty Machinery & Tools",
            image="https://images.unsplash.com/photo-1581092918056-0c4c3acd3789?w=1200",
            link_type="category",
            link_id=categories[4].id,
            is_active=True,
            order=2
        ),
        Banner(
            title="Automotive Parts Hub",
            subtitle="Quality Parts for Every Vehicle",
            image="https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=1200",
            link_type="category",
            link_id=categories[3].id,
            is_active=True,
            order=3
        ),
        Banner(
            title="Home & Kitchen Essentials",
            subtitle="Complete Kitchen Solutions",
            image="https://images.unsplash.com/photo-1556911220-bff31c812dba?w=1200",
            link_type="category",
            link_id=categories[2].id,
            is_active=True,
            order=4
        ),
        Banner(
            title="Join as Seller Today",
            subtitle="Grow Your Business with IndiaMART",
            image="https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=1200",
            link_type="none",
            is_active=True,
            order=5
        ),
        Banner(
            title="Building Materials Direct",
            subtitle="Cement, Steel & More at Wholesale Rates",
            image="https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=1200",
            link_type="category",
            link_id=categories[6].id,
            is_active=True,
            order=6
        ),
        Banner(
            title="Verified Suppliers Network",
            subtitle="Connect with 5000+ Trusted Businesses",
            image="https://images.unsplash.com/photo-1552581234-26160f608093?w=1200",
            link_type="none",
            is_active=True,
            order=7
        ),
    ]
    
    for banner in banners:
        await db.banners.insert_one(banner.dict())
    
    # Get final counts
    user_count = await db.users.count_documents({})
    category_count = await db.categories.count_documents({})
    product_count = await db.products.count_documents({})
    banner_count = await db.banners.count_documents({})
    
    print("\n✅ Enhanced seeding completed successfully!")
    print(f"📊 Final counts:")
    print(f"   - Users: {user_count}")
    print(f"   - Categories: {category_count}")
    print(f"   - Products: {product_count}")
    print(f"   - Banners: {banner_count}")
    
    print("\n🔑 Test credentials:")
    print("   Buyer: buyer@test.com / password123")
    print("   Seller 1: seller@test.com / password123")
    print("   Seller 2: seller2@test.com / password123")
    print("   Seller 3: seller3@test.com / password123")
    print("   Seller 4: seller4@test.com / password123")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_enhanced_data())
