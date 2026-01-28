import uuid
from fastapi import UploadFile, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.courses.activities import Activity, ActivityTypeEnum, ActivitySubTypeEnum
from src.db.courses.chapters import Chapter
from src.db.courses.courses import Course
from src.services.courses.activities.uploads.htmls import save_html_file
from sqlmodel import select

async def create_html_activity(
    name: str,
    chapter_id: int,
    html_file: UploadFile,
    details: dict,
    db_session: AsyncSession,
    user_id: int
) -> Activity:
    """
    Create a new HTML activity
    """
    # Verify chapter exists
    chapter = await db_session.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    # Get course to verify permissions
    course = await db_session.get(Course, chapter.course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Generate activity UUID
    activity_uuid = str(uuid.uuid4())
    
    # Save HTML file
    file_path, filename, file_size = await save_html_file(
        html_file=html_file,
        org_id=course.org_id,
        course_uuid=course.course_uuid,
        activity_uuid=activity_uuid
    )
    
    # Create activity
    activity = Activity(
        activity_uuid=activity_uuid,
        name=name,
        activity_type=ActivityTypeEnum.TYPE_DOCUMENT,
        activity_sub_type=ActivitySubTypeEnum.SUBTYPE_DOCUMENT_HTML,
        details={
            **details,
            "file_path": file_path,
            "filename": filename,
            "file_size": file_size
        }
    )
    
    db_session.add(activity)
    await db_session.commit()
    await db_session.refresh(activity)
    
    return activity
