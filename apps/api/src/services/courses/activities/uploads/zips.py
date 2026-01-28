import io
import zipfile
from fastapi import UploadFile, HTTPException
from src.services.utils.upload_content import upload_content


async def save_zip_file(
    zip_file: UploadFile,
    org_id: int,
    course_uuid: str,
    activity_uuid: str,
):
    """
    Keep LearnHouse expected API: returns (file_path, filename, file_size)
    Validates ZIP, then uploads via upload_content.
    """
    contents = await zip_file.read()

    # validate zip in memory
    try:
        with zipfile.ZipFile(io.BytesIO(contents), "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                raise HTTPException(status_code=400, detail=f"Corrupted ZIP file: {bad}")
    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid ZIP file")

    filename = zip_file.filename or "download.zip"
    if not filename.lower().endswith(".zip"):
        filename = filename + ".zip"

    await upload_content(
        f"courses/{course_uuid}/activities/{activity_uuid}/zip",
        "orgs",
        str(org_id),
        contents,
        filename,
    )

    logical_path = f"orgs/{org_id}/courses/{course_uuid}/activities/{activity_uuid}/zip/{filename}"
    return logical_path, filename, len(contents)


def get_zip_file_path(org_id: int, course_uuid: str, activity_uuid: str, filename: str) -> str:
    return f"orgs/{org_id}/courses/{course_uuid}/activities/{activity_uuid}/zip/{filename}"
