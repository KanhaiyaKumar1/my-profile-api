from fastapi import APIRouter, Depends
from bson.objectid import ObjectId
from ..auth import oauth2
from ap_my_profile.serializers.userSerializers import userResponseEntity

from ap_my_profile.database import User
from .. import schemas

router = APIRouter()


@router.get('/me', response_model=schemas.UserResponse)
def get_me(user_id: str = Depends(oauth2.require_user)):
    user = userResponseEntity(User.find_one({'_id': ObjectId(str(user_id))}))
    return {"status": "success", "user": user}
