from fastapi import UploadFile
from src.services.utils.upload_content import upload_content


async def save_html_file(
    html_file: UploadFile,
    org_id: int,
    course_uuid: str,
    activity_uuid: str,
):
    """
    Keep LearnHouse expected API: returns (file_path, filename, file_size)
    Note: upload_content stores the file; we return a logical path.
    """
    contents = await html_file.read()

    filename = html_file.filename or "index.html"
    if "." not in filename:
        filename = filename + ".html"

    await upload_content(
        f"courses/{course_uuid}/activities/{activity_uuid}/html",
        "orgs",
        str(org_id),
        contents,
        filename,
    )

    # Logical path (used only for metadata)
    logical_path = f"orgs/{org_id}/courses/{course_uuid}/activities/{activity_uuid}/html/{filename}"
    return logical_path, filename, len(contents)


def get_html_file_path(org_id: int, course_uuid: str, activity_uuid: str, filename: str) -> str:
    # Logical path helper
    return f"orgs/{org_id}/courses/{course_uuid}/activities/{activity_uuid}/html/{filename}"
