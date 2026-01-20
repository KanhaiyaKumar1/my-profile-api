from pymongo import mongo_client
import pymongo
from ap_my_profile.config import settings

client = mongo_client.MongoClient(
    settings.DATABASE_URL, serverSelectionTimeoutMS=5000)

try:
    conn = client.server_info()
    print(f'Connected to MongoDB {conn.get("version")}')
except Exception:
    print("Unable to connect to the MongoDB server.")

db = client[settings.MONGO_INITDB_DATABASE]
User = db.users

# Wrap index creation in try-except
try:
    User.create_index([("email", pymongo.ASCENDING)], unique=True)
    print("✅ Email index created successfully")
except Exception as e:
    print(f"⚠️ Could not create index: {e}")


fake_users_db = {}

def get_user_by_email(email: str):
    """Database se user find karo"""
    return fake_users_db.get(email)

def create_user(user_data: dict):
    """Database mein user create karo"""
    fake_users_db[user_data['email']] = user_data
    return user_data    
