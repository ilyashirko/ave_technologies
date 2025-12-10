from fastapi import HTTPException, status, APIRouter
from settings import app
from pydantic import BaseModel


class NewRecordRequest(BaseModel):
    phone: str
    address: str

class UpdateRecordRequest(BaseModel):
    address: str

router = APIRouter(tags=["v1_phones"])


@router.get("/{phone}", response_model=dict)
async def get_record(phone: str):
    address = await app.state.redis.get(phone)
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="phone not found"
        )
    return {"address": address}



@router.post("", status_code=status.HTTP_201_CREATED)
async def new_record(new_record_params: NewRecordRequest):
    import logging
    logging.info(f"GOT request: {new_record_params}")
    is_record_exists = await app.state.redis.exists(new_record_params.phone)
    if is_record_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="phone already exists"
        )
    if not new_record_params.address:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="address cannot be empty"
        )
    await app.state.redis.set(new_record_params.phone, new_record_params.address)




@router.put("/{phone}", status_code=status.HTTP_200_OK)
async def update_record(phone: str, update_record_params: UpdateRecordRequest):
    is_record_exists = await app.state.redis.exists(phone)
    if not is_record_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="phone not found")
    await app.state.redis.set(phone, update_record_params.address)




@router.delete("/{phone}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record(phone: str):
    deleted_record = await app.state.redis.delete(phone)
    if deleted_record == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="phone not found")