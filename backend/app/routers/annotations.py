from fastapi import APIRouter

from ..models.annotation import AnnotationCreate
from ..services.annotation_service import AnnotationService

router = APIRouter(tags=["annotations"])


@router.post("/datasets/{dataset_id}/data/{data_id}/annotate")
async def save_annotation(
    dataset_id: str,
    data_id: str,
    annotation_data: AnnotationCreate
):
    """保存标注（草稿或提交）"""
    result = await AnnotationService.save_annotation(
        dataset_id, data_id, annotation_data
    )
    return result


@router.get("/datasets/{dataset_id}/data/{data_id}/annotation")
async def get_annotation(dataset_id: str, data_id: str):
    """获取标注结果"""
    annotation = await AnnotationService.get_annotation(data_id)
    return annotation

