from flask_pymongo import PyMongo
from datetime import datetime
from bson import ObjectId

mongo = PyMongo()

def create_indexes():
    mongo.db.users.create_index("username", unique=True)
    mongo.db.videos.create_index([("created_at", -1)])
    mongo.db.comments.create_index([("video_id", 1)])

# User helpers
def create_user(username, password_hash):
    user = {"username": username, "password_hash": password_hash, "created_at": datetime.utcnow()}
    res = mongo.db.users.insert_one(user)
    return str(res.inserted_id)

def get_user_by_username(username):
    return mongo.db.users.find_one({"username": username})

# Video helpers
def create_video(user_id, title, filename, thumbnail, metadata):
    video = {
        "user_id": ObjectId(user_id),
        "title": title,
        "filename": filename,
        "thumbnail": thumbnail,
        "metadata": metadata,
        "created_at": datetime.utcnow()
    }
    res = mongo.db.videos.insert_one(video)
    return str(res.inserted_id)

def get_video(video_id):
    return mongo.db.videos.find_one({"_id": ObjectId(video_id)})

# Likes
def add_like(user_id, video_id):
    return mongo.db.likes.update_one({"user_id": ObjectId(user_id), "video_id": ObjectId(video_id)},
                                     {"$setOnInsert": {"user_id": ObjectId(user_id), "video_id": ObjectId(video_id), "created_at": datetime.utcnow()}},
                                     upsert=True)

def count_likes(video_id):
    return mongo.db.likes.count_documents({"video_id": ObjectId(video_id)})

# Comments
def add_comment(user_id, video_id, text, sentiment=None, score=None):
    comment = {
        "user_id": ObjectId(user_id),
        "video_id": ObjectId(video_id),
        "text": text,
        "sentiment": sentiment,
        "score": score,
        "created_at": datetime.utcnow()
    }
    res = mongo.db.comments.insert_one(comment)
    return str(res.inserted_id)

def get_comments(video_id, limit=50):
    return list(mongo.db.comments.find({"video_id": ObjectId(video_id)}).sort("created_at", -1).limit(limit))
