from fastapi import FastAPI, APIRouter, HTTPException, Depends, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import re
import socketio

from models import (
    User, UserCreate, UserLogin, UserResponse, Token,
    Category, CategoryCreate, Product, ProductCreate,
    Wishlist, Cart, CartItemAdd, CartItem,
    Order, OrderCreate, Review, ReviewCreate,
    Chat, ChatCreate, Message, MessageSend, UserRole,
    Banner, BannerCreate, UserAddress, AddressCreate, AddressUpdate
)
from auth import (
    get_password_hash, verify_password, create_access_token, get_current_user
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Socket.IO setup
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*',
    logger=True,
    engineio_logger=True
)

# Create the main app without a prefix
app = FastAPI(title="IndiaMART Marketplace API")

# Wrap with Socket.IO
socket_app = socketio.ASGIApp(sio, app)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Helper function to create slug
def create_slug(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

# ==================== AUTH ROUTES ====================
@api_router.post("/auth/signup", response_model=Token)
async def signup(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_dict = user_data.dict()
    user_dict['password_hash'] = get_password_hash(user_dict.pop('password'))
    user = User(**user_dict)
    
    await db.users.insert_one(user.dict())
    
    # Create token
    access_token = create_access_token(data={"sub": user.id, "email": user.email, "role": user.role})
    
    return Token(
        access_token=access_token,
        user=UserResponse(**user.dict())
    )

@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    # Find user
    user_data = await db.users.find_one({"email": credentials.email})
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not verify_password(credentials.password, user_data['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user = User(**user_data)
    
    # Create token
    access_token = create_access_token(data={"sub": user.id, "email": user.email, "role": user.role})
    
    return Token(
        access_token=access_token,
        user=UserResponse(**user.dict())
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(user_id: str = Depends(get_current_user)):
    user_data = await db.users.find_one({"id": user_id})
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user_data)

# ==================== USER ROUTES ====================
@api_router.put("/users/update", response_model=UserResponse)
async def update_user(
    name: Optional[str] = None,
    phone: Optional[str] = None,
    user_id: str = Depends(get_current_user)
):
    user_data = await db.users.find_one({"id": user_id})
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_fields = {}
    if name:
        update_fields['name'] = name
    if phone:
        update_fields['phone'] = phone
    
    if update_fields:
        update_fields['updated_at'] = datetime.utcnow()
        await db.users.update_one(
            {"id": user_id},
            {"$set": update_fields}
        )
    
    updated_user = await db.users.find_one({"id": user_id})
    return UserResponse(**updated_user)

# ==================== CATEGORY ROUTES ====================
@api_router.get("/categories", response_model=List[Category])
async def get_categories(parent_id: Optional[str] = None):
    query = {"parent_id": parent_id} if parent_id else {"parent_id": None}
    categories = await db.categories.find(query).to_list(1000)
    return [Category(**cat) for cat in categories]

@api_router.post("/categories", response_model=Category)
async def create_category(
    category_data: CategoryCreate,
    user_id: str = Depends(get_current_user)
):
    # Check if user is admin/seller
    user_data = await db.users.find_one({"id": user_id})
    if user_data['role'] not in [UserRole.ADMIN, UserRole.SELLER]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    category = Category(
        **category_data.dict(),
        slug=create_slug(category_data.name)
    )
    await db.categories.insert_one(category.dict())
    return category

# ==================== PRODUCT ROUTES ====================
@api_router.get("/products", response_model=List[Product])
async def get_products(
    search: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: Optional[str] = "created_at",
    skip: int = 0,
    limit: int = 20
):
    query = {}
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"tags": {"$in": [re.compile(search, re.IGNORECASE)]}}
        ]
    
    if category:
        query["category_id"] = category
    
    if min_price is not None or max_price is not None:
        query["price"] = {}
        if min_price is not None:
            query["price"]["$gte"] = min_price
        if max_price is not None:
            query["price"]["$lte"] = max_price
    
    sort_field = sort if sort in ["price", "created_at", "rating"] else "created_at"
    products = await db.products.find(query).sort(sort_field, -1).skip(skip).limit(limit).to_list(limit)
    
    return [Product(**prod) for prod in products]

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product_data = await db.products.find_one({"id": product_id})
    if not product_data:
        raise HTTPException(status_code=404, detail="Product not found")
    return Product(**product_data)

@api_router.post("/products", response_model=Product)
async def create_product(
    product_data: ProductCreate,
    user_id: str = Depends(get_current_user)
):
    # Check if user is seller
    user_data = await db.users.find_one({"id": user_id})
    if user_data['role'] not in [UserRole.SELLER, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Only sellers can create products")
    
    product = Product(
        **product_data.dict(),
        seller_id=user_id,
        seller_name=user_data.get('name'),
        seller_phone=user_data.get('phone'),
        seller_email=user_data.get('email'),
        slug=create_slug(product_data.title)
    )
    await db.products.insert_one(product.dict())
    return product

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: str,
    product_data: ProductCreate,
    user_id: str = Depends(get_current_user)
):
    # Check if product exists and user is owner
    existing_product = await db.products.find_one({"id": product_id})
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if existing_product['seller_id'] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    updated_data = product_data.dict()
    updated_data['updated_at'] = datetime.utcnow()
    updated_data['slug'] = create_slug(product_data.title)
    
    await db.products.update_one(
        {"id": product_id},
        {"$set": updated_data}
    )
    
    updated_product = await db.products.find_one({"id": product_id})
    return Product(**updated_product)

@api_router.delete("/products/{product_id}")
async def delete_product(
    product_id: str,
    user_id: str = Depends(get_current_user)
):
    # Check if product exists and user is owner
    existing_product = await db.products.find_one({"id": product_id})
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if existing_product['seller_id'] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.products.delete_one({"id": product_id})
    return {"message": "Product deleted successfully"}

@api_router.get("/products/seller/{seller_id}", response_model=List[Product])
async def get_seller_products(
    seller_id: str,
    skip: int = 0,
    limit: int = 20
):
    products = await db.products.find({"seller_id": seller_id}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    return [Product(**prod) for prod in products]

# ==================== WISHLIST ROUTES ====================
@api_router.get("/wishlist")
async def get_wishlist(user_id: str = Depends(get_current_user)):
    wishlist = await db.wishlists.find_one({"user_id": user_id})
    if not wishlist:
        wishlist = Wishlist(user_id=user_id).dict()
        await db.wishlists.insert_one(wishlist)
    
    # Get product details
    product_ids = wishlist.get('product_ids', [])
    products = []
    for pid in product_ids:
        product = await db.products.find_one({"id": pid})
        if product:
            products.append(Product(**product))
    
    return {"products": products}

@api_router.post("/wishlist/{product_id}")
async def add_to_wishlist(product_id: str, user_id: str = Depends(get_current_user)):
    wishlist = await db.wishlists.find_one({"user_id": user_id})
    
    if not wishlist:
        wishlist = Wishlist(user_id=user_id, product_ids=[product_id])
        await db.wishlists.insert_one(wishlist.dict())
    else:
        if product_id not in wishlist.get('product_ids', []):
            await db.wishlists.update_one(
                {"user_id": user_id},
                {"$push": {"product_ids": product_id}, "$set": {"updated_at": datetime.utcnow()}}
            )
    
    return {"message": "Added to wishlist"}

@api_router.delete("/wishlist/{product_id}")
async def remove_from_wishlist(product_id: str, user_id: str = Depends(get_current_user)):
    await db.wishlists.update_one(
        {"user_id": user_id},
        {"$pull": {"product_ids": product_id}, "$set": {"updated_at": datetime.utcnow()}}
    )
    return {"message": "Removed from wishlist"}

# ==================== CART ROUTES ====================
@api_router.get("/cart")
async def get_cart(user_id: str = Depends(get_current_user)):
    cart = await db.carts.find_one({"user_id": user_id})
    if not cart:
        cart = Cart(user_id=user_id).dict()
        await db.carts.insert_one(cart)
        return {"items": [], "total": 0}
    
    # Get product details for each item
    items_with_details = []
    total = 0
    for item in cart.get('items', []):
        product = await db.products.find_one({"id": item['product_id']})
        if product:
            items_with_details.append({
                **item,
                "product": Product(**product).dict()
            })
            total += item['price_snapshot'] * item['quantity']
    
    return {"items": items_with_details, "total": total}

@api_router.post("/cart/add")
async def add_to_cart(item: CartItemAdd, user_id: str = Depends(get_current_user)):
    # Get product
    product = await db.products.find_one({"id": item.product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    cart = await db.carts.find_one({"user_id": user_id})
    
    cart_item = CartItem(
        product_id=item.product_id,
        quantity=item.quantity,
        price_snapshot=product['price']
    )
    
    if not cart:
        cart = Cart(user_id=user_id, items=[cart_item.dict()])
        await db.carts.insert_one(cart.dict())
    else:
        # Check if item exists
        existing_items = cart.get('items', [])
        found = False
        for i, existing_item in enumerate(existing_items):
            if existing_item['product_id'] == item.product_id:
                existing_items[i]['quantity'] += item.quantity
                found = True
                break
        
        if not found:
            existing_items.append(cart_item.dict())
        
        await db.carts.update_one(
            {"user_id": user_id},
            {"$set": {"items": existing_items, "updated_at": datetime.utcnow()}}
        )
    
    return {"message": "Added to cart"}

@api_router.post("/cart/update")
async def update_cart_item(
    product_id: str = Query(...),
    quantity: int = Query(...),
    user_id: str = Depends(get_current_user)
):
    cart = await db.carts.find_one({"user_id": user_id})
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    items = cart.get('items', [])
    for item in items:
        if item['product_id'] == product_id:
            item['quantity'] = quantity
            break
    
    await db.carts.update_one(
        {"user_id": user_id},
        {"$set": {"items": items, "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Cart updated"}

@api_router.delete("/cart/remove/{product_id}")
async def remove_from_cart(product_id: str, user_id: str = Depends(get_current_user)):
    await db.carts.update_one(
        {"user_id": user_id},
        {"$pull": {"items": {"product_id": product_id}}, "$set": {"updated_at": datetime.utcnow()}}
    )
    return {"message": "Removed from cart"}

# ==================== ORDER ROUTES ====================
@api_router.post("/orders/create", response_model=Order)
async def create_order(order_data: OrderCreate, user_id: str = Depends(get_current_user)):
    # Calculate total
    total = sum(item.price * item.quantity for item in order_data.items)
    
    order = Order(
        user_id=user_id,
        items=[item.dict() for item in order_data.items],
        shipping_address=order_data.shipping_address.dict(),
        total=total,
        status_history=[{
            "status": "pending",
            "timestamp": datetime.utcnow().isoformat()
        }]
    )
    
    await db.orders.insert_one(order.dict())
    
    # Clear cart
    await db.carts.update_one(
        {"user_id": user_id},
        {"$set": {"items": [], "updated_at": datetime.utcnow()}}
    )
    
    return order

@api_router.get("/orders", response_model=List[Order])
async def get_orders(user_id: str = Depends(get_current_user)):
    orders = await db.orders.find({"user_id": user_id}).sort("created_at", -1).to_list(100)
    return [Order(**order) for order in orders]

@api_router.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: str, user_id: str = Depends(get_current_user)):
    order_data = await db.orders.find_one({"id": order_id, "user_id": user_id})
    if not order_data:
        raise HTTPException(status_code=404, detail="Order not found")
    return Order(**order_data)

# ==================== RAZORPAY PAYMENT ROUTES ====================
@api_router.post("/orders/razorpay/create")
async def create_razorpay_order(order_data: OrderCreate, user_id: str = Depends(get_current_user)):
    """Create a Razorpay order and return order_id for payment"""
    import razorpay
    import hmac
    import hashlib
    
    # Calculate total
    total = sum(item.price * item.quantity for item in order_data.items)
    
    # Initialize Razorpay client
    razorpay_key_id = os.getenv('RAZORPAY_KEY_ID')
    razorpay_key_secret = os.getenv('RAZORPAY_KEY_SECRET')
    
    if not razorpay_key_id or not razorpay_key_secret:
        raise HTTPException(status_code=500, detail="Razorpay credentials not configured")
    
    client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))
    
    # Create Razorpay order
    razorpay_order = client.order.create({
        'amount': int(total * 100),  # Amount in paise
        'currency': 'INR',
        'payment_capture': 1
    })
    
    # Create order in database with pending status
    order = Order(
        user_id=user_id,
        items=[item.dict() for item in order_data.items],
        shipping_address=order_data.shipping_address.dict(),
        total=total,
        payment_id=razorpay_order['id'],
        status="pending",
        status_history=[{
            "status": "pending",
            "timestamp": datetime.utcnow().isoformat()
        }]
    )
    
    await db.orders.insert_one(order.dict())
    
    return {
        "order_id": razorpay_order['id'],
        "amount": total,
        "currency": "INR",
        "key": razorpay_key_id,
        "db_order_id": order.id
    }

@api_router.post("/orders/razorpay/verify")
async def verify_razorpay_payment(
    razorpay_payment_id: str,
    razorpay_order_id: str,
    razorpay_signature: str,
    user_id: str = Depends(get_current_user)
):
    """Verify Razorpay payment signature"""
    import hmac
    import hashlib
    
    razorpay_key_secret = os.getenv('RAZORPAY_KEY_SECRET')
    
    if not razorpay_key_secret:
        raise HTTPException(status_code=500, detail="Razorpay credentials not configured")
    
    # Verify signature
    generated_signature = hmac.new(
        razorpay_key_secret.encode(),
        f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
        hashlib.sha256
    ).hexdigest()
    
    if generated_signature != razorpay_signature:
        raise HTTPException(status_code=400, detail="Invalid payment signature")
    
    # Update order status
    order = await db.orders.find_one({"payment_id": razorpay_order_id, "user_id": user_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    await db.orders.update_one(
        {"id": order['id']},
        {
            "$set": {
                "status": "confirmed",
                "payment_status": "paid",
                "razorpay_payment_id": razorpay_payment_id,
                "updated_at": datetime.utcnow()
            },
            "$push": {
                "status_history": {
                    "status": "confirmed",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        }
    )
    
    # Clear user's cart
    await db.carts.update_one(
        {"user_id": user_id},
        {"$set": {"items": [], "updated_at": datetime.utcnow()}}
    )
    
    return {
        "success": True,
        "message": "Payment verified successfully",
        "order_id": order['id']
    }

# ==================== REVIEW ROUTES ====================
@api_router.post("/reviews", response_model=Review)
async def create_review(review_data: ReviewCreate, user_id: str = Depends(get_current_user)):
    # Get user info
    user_data = await db.users.find_one({"id": user_id})
    
    review = Review(
        **review_data.dict(),
        user_id=user_id,
        user_name=user_data['name']
    )
    
    await db.reviews.insert_one(review.dict())
    
    # Update product rating
    reviews = await db.reviews.find({"product_id": review_data.product_id}).to_list(1000)
    avg_rating = sum(r['rating'] for r in reviews) / len(reviews)
    
    await db.products.update_one(
        {"id": review_data.product_id},
        {"$set": {"rating": avg_rating, "review_count": len(reviews)}}
    )
    
    return review

@api_router.get("/reviews/{product_id}", response_model=List[Review])
async def get_product_reviews(product_id: str):
    reviews = await db.reviews.find({"product_id": product_id}).sort("created_at", -1).to_list(100)
    return [Review(**review) for review in reviews]

# ==================== CHAT ROUTES ====================
@api_router.post("/chat/create", response_model=Chat)
async def create_chat(chat_data: ChatCreate, user_id: str = Depends(get_current_user)):
    # Check if chat already exists
    existing_chat = await db.chats.find_one({
        "participants": {"$all": [user_id, chat_data.recipient_id]},
        "product_id": chat_data.product_id
    })
    
    if existing_chat:
        return Chat(**existing_chat)
    
    messages = []
    if chat_data.initial_message:
        messages = [Message(
            sender_id=user_id,
            text=chat_data.initial_message
        ).dict()]
    
    chat = Chat(
        participants=[user_id, chat_data.recipient_id],
        product_id=chat_data.product_id,
        messages=messages
    )
    
    await db.chats.insert_one(chat.dict())
    return chat

@api_router.get("/chat", response_model=List[Chat])
async def get_chats(user_id: str = Depends(get_current_user)):
    chats = await db.chats.find({"participants": user_id}).sort("updated_at", -1).to_list(100)
    return [Chat(**chat) for chat in chats]

@api_router.get("/chat/{chat_id}", response_model=Chat)
async def get_chat(chat_id: str, user_id: str = Depends(get_current_user)):
    chat_data = await db.chats.find_one({"id": chat_id, "participants": user_id})
    if not chat_data:
        raise HTTPException(status_code=404, detail="Chat not found")
    return Chat(**chat_data)

@api_router.post("/chat/{chat_id}/message")
async def send_message(
    chat_id: str,
    text: str = Query(...),
    user_id: str = Depends(get_current_user)
):
    chat = await db.chats.find_one({"id": chat_id, "participants": user_id})
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    message = Message(sender_id=user_id, text=text)
    
    await db.chats.update_one(
        {"id": chat_id},
        {
            "$push": {"messages": message.dict()},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    return {"message": "Message sent"}

# ==================== BANNER ROUTES ====================
@api_router.get("/banners", response_model=List[Banner])
async def get_banners():
    banners = await db.banners.find({"is_active": True}).sort("order", 1).to_list(100)
    return [Banner(**banner) for banner in banners]

@api_router.post("/banners", response_model=Banner)
async def create_banner(
    banner_data: BannerCreate,
    user_id: str = Depends(get_current_user)
):
    # Check if user is admin
    user_data = await db.users.find_one({"id": user_id})
    if user_data['role'] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can create banners")
    
    banner = Banner(**banner_data.dict())
    await db.banners.insert_one(banner.dict())
    return banner

# ==================== ADDRESS ROUTES ====================
@api_router.get("/address", response_model=List[UserAddress])
async def get_user_addresses(user_id: str = Depends(get_current_user)):
    addresses = await db.addresses.find({"user_id": user_id}).to_list(100)
    return [UserAddress(**addr) for addr in addresses]

@api_router.post("/address", response_model=UserAddress)
async def create_address(
    address_data: AddressCreate,
    user_id: str = Depends(get_current_user)
):
    # If this is marked as default, unset other default addresses
    if address_data.is_default:
        await db.addresses.update_many(
            {"user_id": user_id},
            {"$set": {"is_default": False}}
        )
    
    address = UserAddress(
        user_id=user_id,
        **address_data.dict()
    )
    await db.addresses.insert_one(address.dict())
    return address

@api_router.put("/address/{address_id}", response_model=UserAddress)
async def update_address(
    address_id: str,
    address_data: AddressUpdate,
    user_id: str = Depends(get_current_user)
):
    # Check if address exists and belongs to user
    existing_address = await db.addresses.find_one({"id": address_id, "user_id": user_id})
    if not existing_address:
        raise HTTPException(status_code=404, detail="Address not found")
    
    # If this is being set as default, unset other default addresses
    if address_data.is_default:
        await db.addresses.update_many(
            {"user_id": user_id, "id": {"$ne": address_id}},
            {"$set": {"is_default": False}}
        )
    
    updated_data = {k: v for k, v in address_data.dict().items() if v is not None}
    updated_data['updated_at'] = datetime.utcnow()
    
    await db.addresses.update_one(
        {"id": address_id},
        {"$set": updated_data}
    )
    
    updated_address = await db.addresses.find_one({"id": address_id})
    return UserAddress(**updated_address)

@api_router.delete("/address/{address_id}")
async def delete_address(address_id: str, user_id: str = Depends(get_current_user)):
    result = await db.addresses.delete_one({"id": address_id, "user_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Address not found")
    return {"message": "Address deleted successfully"}

# ==================== SOCKET.IO EVENTS ====================
@sio.event
async def connect(sid, environ):
    logger.info(f"Client connected: {sid}")
    await sio.emit('connection_established', {'sid': sid}, room=sid)

@sio.event
async def disconnect(sid):
    logger.info(f"Client disconnected: {sid}")

@sio.event
async def join_chat(sid, data):
    """Join a chat room"""
    chat_id = data.get('chat_id')
    if chat_id:
        await sio.enter_room(sid, chat_id)
        logger.info(f"Client {sid} joined chat room {chat_id}")
        await sio.emit('joined_chat', {'chat_id': chat_id}, room=sid)

@sio.event
async def leave_chat(sid, data):
    """Leave a chat room"""
    chat_id = data.get('chat_id')
    if chat_id:
        await sio.leave_room(sid, chat_id)
        logger.info(f"Client {sid} left chat room {chat_id}")

@sio.event
async def send_message(sid, data):
    """Handle incoming chat messages"""
    try:
        chat_id = data.get('chat_id')
        text = data.get('text')
        sender_id = data.get('sender_id')
        
        if not all([chat_id, text, sender_id]):
            await sio.emit('error', {'message': 'Missing required fields'}, room=sid)
            return
        
        # Verify chat exists and user is participant
        chat = await db.chats.find_one({"id": chat_id, "participants": sender_id})
        if not chat:
            await sio.emit('error', {'message': 'Chat not found or unauthorized'}, room=sid)
            return
        
        # Create message
        message = Message(
            sender_id=sender_id,
            text=text,
            attachments=data.get('attachments', [])
        )
        
        # Save to database
        await db.chats.update_one(
            {"id": chat_id},
            {
                "$push": {"messages": message.dict()},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        
        # Broadcast to chat room
        await sio.emit('new_message', {
            'chat_id': chat_id,
            'message': message.dict()
        }, room=chat_id)
        
        logger.info(f"Message sent in chat {chat_id} by user {sender_id}")
        
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}")
        await sio.emit('error', {'message': str(e)}, room=sid)

# ==================== SELLER ANALYTICS ROUTES ====================
@api_router.get("/seller/analytics")
async def get_seller_analytics(user_id: str = Depends(get_current_user)):
    """Get real-time analytics for seller"""
    # Check if user is seller
    user_data = await db.users.find_one({"id": user_id})
    if user_data['role'] not in [UserRole.SELLER, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Only sellers can access analytics")
    
    # Get total products
    total_products = await db.products.count_documents({"seller_id": user_id})
    
    # Get all orders that contain seller's products
    all_orders = await db.orders.find().to_list(10000)
    seller_orders = []
    total_revenue = 0
    product_sales = {}
    
    for order in all_orders:
        order_has_seller_product = False
        for item in order.get('items', []):
            # Check if this product belongs to the seller
            product = await db.products.find_one({"id": item['product_id']})
            if product and product.get('seller_id') == user_id:
                order_has_seller_product = True
                # Track revenue
                item_revenue = item['price'] * item['quantity']
                total_revenue += item_revenue
                
                # Track product sales count
                product_id = item['product_id']
                if product_id not in product_sales:
                    product_sales[product_id] = {
                        'product_id': product_id,
                        'title': item['title'],
                        'quantity_sold': 0,
                        'revenue': 0
                    }
                product_sales[product_id]['quantity_sold'] += item['quantity']
                product_sales[product_id]['revenue'] += item_revenue
        
        if order_has_seller_product:
            seller_orders.append(order)
    
    # Get total orders received
    total_orders = len(seller_orders)
    
    # Calculate conversion rate (orders / products)
    conversion_rate = (total_orders / total_products * 100) if total_products > 0 else 0
    
    # Get most sold products (top 5)
    most_sold_products = sorted(
        product_sales.values(),
        key=lambda x: x['quantity_sold'],
        reverse=True
    )[:5]
    
    # Calculate weekly and monthly data
    from collections import defaultdict
    weekly_sales = defaultdict(float)
    monthly_sales = defaultdict(float)
    
    for order in seller_orders:
        order_date = order.get('created_at', datetime.utcnow())
        if isinstance(order_date, str):
            order_date = datetime.fromisoformat(order_date.replace('Z', '+00:00'))
        
        week_key = order_date.strftime('%Y-W%U')
        month_key = order_date.strftime('%Y-%m')
        
        # Calculate order value for seller's products
        order_value = 0
        for item in order.get('items', []):
            product = await db.products.find_one({"id": item['product_id']})
            if product and product.get('seller_id') == user_id:
                order_value += item['price'] * item['quantity']
        
        weekly_sales[week_key] += order_value
        monthly_sales[month_key] += order_value
    
    # Get last 4 weeks and 6 months for charts
    weekly_data = [{"week": k, "revenue": v} for k, v in sorted(weekly_sales.items())[-4:]]
    monthly_data = [{"month": k, "revenue": v} for k, v in sorted(monthly_sales.items())[-6:]]
    
    return {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "conversion_rate": round(conversion_rate, 2),
        "most_sold_products": most_sold_products,
        "weekly_data": weekly_data,
        "monthly_data": monthly_data
    }

@api_router.get("/seller/orders")
async def get_seller_orders(
    user_id: str = Depends(get_current_user),
    skip: int = 0,
    limit: int = 20
):
    """Get orders that contain seller's products"""
    # Check if user is seller
    user_data = await db.users.find_one({"id": user_id})
    if user_data['role'] not in [UserRole.SELLER, UserRole.ADMIN]:
        raise HTTPException(status_code=403, detail="Only sellers can access orders")
    
    # Get all orders
    all_orders = await db.orders.find().sort("created_at", -1).to_list(1000)
    seller_orders = []
    
    for order in all_orders:
        # Filter items to only include seller's products
        seller_items = []
        for item in order.get('items', []):
            product = await db.products.find_one({"id": item['product_id']})
            if product and product.get('seller_id') == user_id:
                seller_items.append(item)
        
        if seller_items:
            order_copy = order.copy()
            order_copy['items'] = seller_items
            seller_orders.append(order_copy)
    
    # Apply pagination
    paginated_orders = seller_orders[skip:skip + limit]
    
    return {
        "orders": [Order(**order) for order in paginated_orders],
        "total": len(seller_orders)
    }

# ==================== USER ROLE SWITCHING ====================
@api_router.put("/users/switch-role")
async def switch_user_role(user_id: str = Depends(get_current_user)):
    """Toggle user role between buyer and seller"""
    user_data = await db.users.find_one({"id": user_id})
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    current_role = user_data.get('role')
    
    # Toggle between buyer and seller
    if current_role == UserRole.BUYER:
        new_role = UserRole.SELLER
    elif current_role == UserRole.SELLER:
        new_role = UserRole.BUYER
    else:
        # Admin cannot switch
        raise HTTPException(status_code=403, detail="Admin role cannot be switched")
    
    # Update user role
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"role": new_role, "updated_at": datetime.utcnow()}}
    )
    
    # Get updated user
    updated_user = await db.users.find_one({"id": user_id})
    
    return {
        "success": True,
        "message": f"Role switched to {new_role}",
        "user": UserResponse(**updated_user)
    }

# Root route
@api_router.get("/")
async def root():
    return {"message": "IndiaMART Marketplace API", "version": "1.0.0"}

# Seed data endpoint (for development/testing)
@api_router.post("/seed")
async def seed_database():
    """Seed the database with initial data"""
    try:
        # Clear existing data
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
        
        # Create products
        products = [
            Product(
                title="Premium Wireless Headphones",
                slug="premium-wireless-headphones",
                description="High-quality wireless headphones with noise cancellation.",
                images=[],
                price=2999.00,
                moq=1,
                unit="piece",
                category_id=categories[0].id,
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
                description="Full HD Smart LED TV with built-in streaming apps.",
                images=[],
                price=34999.00,
                moq=1,
                unit="piece",
                category_id=categories[0].id,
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
                description="Comfortable cotton t-shirt for everyday wear.",
                images=[],
                price=499.00,
                moq=5,
                unit="piece",
                category_id=categories[1].id,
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
                description="Premium 5-piece stainless steel cookware set.",
                images=[],
                price=3999.00,
                moq=1,
                unit="set",
                category_id=categories[2].id,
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
                description="Universal fit car floor mats. Waterproof and easy to clean.",
                images=[],
                price=799.00,
                moq=1,
                unit="set",
                category_id=categories[3].id,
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
                description="Heavy-duty safety helmet for industrial use.",
                images=[],
                price=599.00,
                moq=10,
                unit="piece",
                category_id=categories[4].id,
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
        ]
        
        for product in products:
            await db.products.insert_one(product.dict())
        
        # Create banners
        banners = [
            Banner(
                title="Premium Electronics",
                subtitle="Wholesale Tech Components & Devices",
                image="https://images.unsplash.com/photo-1603732551681-2e91159b9dc2?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzF8MHwxfHNlYXJjaHwxfHxlbGVjdHJvbmljc3xlbnwwfHx8Ymx1ZXwxNzYwNjgzMzE1fDA&ixlib=rb-4.1.0&q=85",
                link_type="category",
                link_id=categories[0].id,
                is_active=True,
                order=0
            ),
            Banner(
                title="Trusted B2B Marketplace",
                subtitle="Connect with Verified Suppliers Nationwide",
                image="https://images.unsplash.com/photo-1462556791646-c201b8241a94?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzZ8MHwxfHNlYXJjaHwyfHxidXNpbmVzc3xlbnwwfHx8Ymx1ZXwxNzYwNjgzMzExfDA&ixlib=rb-4.1.0&q=85",
                link_type="none",
                is_active=True,
                order=1
            ),
            Banner(
                title="Industrial Equipment",
                subtitle="Heavy-Duty Manufacturing Solutions",
                image="https://images.pexels.com/photos/615670/pexels-photo-615670.jpeg",
                link_type="category",
                link_id=categories[4].id,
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
        
        return {
            "success": True,
            "message": "Database seeded successfully",
            "data": {
                "users": user_count,
                "categories": category_count,
                "products": product_count,
                "banners": banner_count
            },
            "test_credentials": {
                "buyer": {"email": "buyer@test.com", "password": "password123"},
                "seller": {"email": "seller@test.com", "password": "password123"}
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Seeding failed: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
