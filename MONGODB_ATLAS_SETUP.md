# MongoDB Atlas Setup and Seeding Guide

## Current Status

✅ **Completed:**
- Created `/app/backend/.env` with MongoDB Atlas connection string
- Added all required environment variables (JWT, Razorpay, Email, OAuth, Twilio)
- Backend configured to connect to MongoDB Atlas
- Created seed scripts for populating data
- Added API endpoint for seeding: `POST /api/seed`

## MongoDB Atlas Connection Issue

The application is currently experiencing SSL handshake errors when connecting to MongoDB Atlas:
```
SSL: TLSV1_ALERT_INTERNAL_ERROR
```

This error typically indicates:
1. **IP Address not whitelisted** in MongoDB Atlas Network Access settings
2. **Cluster is paused or inactive**
3. **Network/firewall restrictions**

## How to Fix the Connection

### Step 1: Whitelist IP Address in MongoDB Atlas

1. Go to [MongoDB Atlas Dashboard](https://cloud.mongodb.com/)
2. Navigate to **Network Access** (left sidebar)
3. Click **"Add IP Address"**
4. Select **"Allow Access from Anywhere" (0.0.0.0/0)** - Recommended for testing
5. Click **"Confirm"**
6. Wait 1-2 minutes for the change to propagate

### Step 2: Verify Cluster is Active

1. Go to **Database** section in Atlas
2. Ensure your cluster `Cluster0` is **running** (not paused)
3. If paused, click **"Resume"**

### Step 3: Verify Connection String

Current connection string in `/app/backend/.env`:
```
MONGO_URL=mongodb+srv://chandramouli6429_db_user:vmFK0u2VVrXguMow@cluster0.z2zi66l.mongodb.net/?retryWrites=true&w=majority&ssl=true&ssl_cert_reqs=CERT_NONE
DB_NAME=indiamart_marketplace
```

## How to Seed Data (Once Connection Works)

### Method 1: Using API Endpoint (Recommended)

Once the MongoDB Atlas connection is working, call the seeding endpoint:

```bash
curl -X POST http://localhost:8001/api/seed
```

This will:
- Clear existing data
- Create 3 users (1 buyer, 2 sellers)
- Create 5 categories
- Create 6 products
- Create 3 banners

### Method 2: Using Python Script

```bash
cd /app/backend
python seed_sync.py
```

### Method 3: Using MongoDB Compass

1. Download [MongoDB Compass](https://www.mongodb.com/products/compass)
2. Connect using the connection string:
   ```
   mongodb+srv://chandramouli6429_db_user:vmFK0u2VVrXguMow@cluster0.z2zi66l.mongodb.net/
   ```
3. Import data manually from the seed files

## Seed Data Structure

### Users (3)
- **Buyer**: buyer@test.com / password123
- **Seller 1**: seller@test.com / password123
- **Seller 2**: seller2@test.com / password123

### Categories (5)
1. Electronics
2. Fashion
3. Home & Kitchen
4. Automotive
5. Industrial

### Products (6)
1. Premium Wireless Headphones (₹2,999)
2. Samsung Smart TV 43 Inch (₹34,999)
3. Men's Casual T-Shirt (₹499)
4. Stainless Steel Cookware Set (₹3,999)
5. Car Floor Mats Set (₹799)
6. Industrial Safety Helmet (₹599)

### Banners (3)
1. Premium Electronics
2. Trusted B2B Marketplace
3. Industrial Equipment

## Verifying the Connection

### Test 1: Check API Health
```bash
curl http://localhost:8001/api/
```
Expected: `{"message":"IndiaMART Marketplace API","version":"1.0.0"}`

### Test 2: Check Categories (after seeding)
```bash
curl http://localhost:8001/api/categories
```
Expected: Array of 5 categories

### Test 3: Check Products (after seeding)
```bash
curl http://localhost:8001/api/products
```
Expected: Array of 6 products

## Next Steps

1. **Fix IP Whitelisting**: Add 0.0.0.0/0 to MongoDB Atlas Network Access
2. **Restart Backend**: `sudo supervisorctl restart backend`
3. **Seed Data**: Call `POST /api/seed` endpoint
4. **Verify Data**: Check categories and products endpoints
5. **Test Frontend**: Verify that home page loads categories, banners, and products

## Troubleshooting

### If Still Getting SSL Errors:
1. Check if your MongoDB Atlas cluster is on a paid tier (free tier M0 sometimes has limitations)
2. Verify the username and password are correct
3. Try connecting from MongoDB Compass first to verify credentials
4. Check if there are any Atlas service issues: https://status.mongodb.com/

### If Data Doesn't Appear in Frontend:
1. Check browser console for API errors
2. Verify backend is running: `sudo supervisorctl status backend`
3. Check backend logs: `tail -f /var/log/supervisor/backend.err.log`
4. Restart frontend: `sudo supervisorctl restart expo`

## Files Created

1. `/app/backend/.env` - Environment variables with MongoDB Atlas connection
2. `/app/backend/seed_sync.py` - Synchronous seed script
3. `/app/backend/seed_atlas.py` - Async seed script with SSL configuration
4. `/app/backend/server.py` - Added `/api/seed` endpoint

## Connection String Explanation

```
mongodb+srv://[username]:[password]@[cluster].mongodb.net/?[options]
```

- **Protocol**: `mongodb+srv://` (DNS Seedlist)
- **Username**: `chandramouli6429_db_user`
- **Password**: `vmFK0u2VVrXguMow`
- **Cluster**: `cluster0.z2zi66l.mongodb.net`
- **Options**: 
  - `retryWrites=true` - Retry failed writes
  - `w=majority` - Write concern
  - `ssl=true` - Enable SSL
  - `ssl_cert_reqs=CERT_NONE` - Skip certificate validation

## Support

If you continue to experience connection issues after whitelisting the IP:
1. Share a screenshot of MongoDB Atlas Network Access settings
2. Verify the cluster is active in the Atlas dashboard
3. Try creating a new database user with a simple password (no special characters)
