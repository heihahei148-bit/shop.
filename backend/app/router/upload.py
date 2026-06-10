from fastapi import APIRouter, Depends, File, UploadFile

from app.router.user import require_admin
from app.utils.oss import upload_image_to_oss
from app.utils.response import success


router = APIRouter(prefix="/uploads", tags=["文件上传"])


@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user=Depends(require_admin),
):
    data = await upload_image_to_oss(file)
    return success(data=data, message="上传成功")
