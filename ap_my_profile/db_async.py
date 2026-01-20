from motor.motor_asyncio import AsyncIOMotorClient
from ap_my_profile.config import settings

class Database:
    client: AsyncIOMotorClient = None

db_instance = Database()

async def get_database():
    return db_instance.client[settings.MONGO_INITDB_DATABASE]

async def connect_to_mongo():
    db_instance.client = AsyncIOMotorClient(settings.DATABASE_URL)
    print("✅ Connected to MongoDB (Async)")

async def close_mongo_connection():
    db_instance.client.close()
    print("❌ Closed MongoDB connection")


# Ye naya function add karo
async def setup_indexes():
    """Setup database indexes including TTL for OTPs"""
    db = await get_database()
    
    try:
        # Create TTL index for automatic OTP deletion
        await db.otps.create_index(
            "expires_at",
            expireAfterSeconds=0  # Delete immediately when expires_at time passes
        )
        print("✅ TTL index created for OTPs collection")
    except Exception as e:
        print(f"⚠️ Error creating index: {e}")
