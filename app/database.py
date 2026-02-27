import logging
from app.core.config import settings

# Logging setup taaki pata chale connection kahan ho raha hai
logger = logging.getLogger("uvicorn")

class _InsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id

class _Cursor:
    def __init__(self, docs):
        self._docs = list(docs)

    def sort(self, field, direction):
        reverse = direction == -1
        self._docs.sort(key=lambda d: d.get(field), reverse=reverse)
        return self

    def limit(self, n):
        self._docs = self._docs[:n]
        return self

    async def to_list(self, length=None):
        return self._docs[:length] if length else self._docs

class _Collection:
    def __init__(self):
        self._docs = []
        self._id_seq = 1

    async def find_one(self, query):
        for doc in self._docs:
            if all(doc.get(k) == v for k, v in query.items()):
                return doc
        return None

    async def insert_one(self, doc):
        stored = dict(doc)
        if "_id" not in stored:
            stored["_id"] = self._id_seq
            self._id_seq += 1
        self._docs.append(stored)
        return _InsertResult(stored["_id"])

    async def update_one(self, query, update):
        doc = await self.find_one(query)
        if not doc:
            return None
        # Handle $set logic
        if "$set" in update:
            for key, value in update["$set"].items():
                doc[key] = value
        return None

    def find(self, query=None):
        return _Cursor(self._docs)

class _InMemoryDB:
    def __init__(self):
        self._collections = {}

    def __getitem__(self, name):
        if name not in self._collections:
            self._collections[name] = _Collection()
        return self._collections[name]

    def __getattr__(self, name):
        return self[name]

# --- Database Connection Logic ---
try:
    from motor.motor_asyncio import AsyncIOMotorClient
    
    # Settings se URL aur DB Name uthana (Jo humne config.py me fix kiya tha)
    client = AsyncIOMotorClient(settings.MONGO_URL)
    db = client[settings.DB_NAME]
    logger.info(f"Connected to MongoDB: {settings.DB_NAME}")
    
except (ModuleNotFoundError, Exception) as e:
    logger.warning(f"Using In-Memory Database fallback. Reason: {str(e)}")
    db = _InMemoryDB()

# Global collection instance
users_col = db["users"]