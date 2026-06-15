from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.roadmap import Roadmap
from app.models.user import User
from app.schemas.roadmap import RoadmapGenerateRequest, RoadmapStep
from app.utils.ai_client import (
    ROADMAP_SYSTEM_PROMPT,
    _build_roadmap_prompt,
    generate_json_completion,
)
from app.utils.exceptions import BadRequestException, NotFoundException

settings = get_settings()


class RoadmapService:
    @staticmethod
    async def generate_roadmap(
        db: Session, user: User, data: RoadmapGenerateRequest
    ) -> Roadmap:
        prompt = _build_roadmap_prompt(
            domain=data.domain.value,
            experience_level=data.experience_level.value,
            full_name=user.full_name,
            college=user.college,
            branch=user.branch,
            year=user.year,
            skills=user.skills,
            goals=data.goals,
        )

        ai_result = await generate_json_completion(
            prompt, ROADMAP_SYSTEM_PROMPT, error_context="roadmap"
        )

        steps_raw = ai_result.get("steps", [])
        if not steps_raw:
            raise BadRequestException("AI returned an empty roadmap")

        steps = [RoadmapStep(**step).model_dump() for step in steps_raw]

        roadmap = Roadmap(
            user_id=user.id,
            domain=data.domain.value,
            experience_level=data.experience_level.value,
            title=ai_result.get("title", f"{data.domain.value.replace('_', ' ').title()} Roadmap"),
            summary=ai_result.get("summary"),
            estimated_duration_weeks=ai_result.get("estimated_duration_weeks"),
            steps=steps,
            goals=data.goals,
        )
        db.add(roadmap)
        db.commit()
        db.refresh(roadmap)
        roadmap.is_demo = settings.demo_mode
        return roadmap

    @staticmethod
    def list_roadmaps(db: Session, user: User) -> list[Roadmap]:
        return (
            db.query(Roadmap)
            .filter(Roadmap.user_id == user.id)
            .order_by(Roadmap.created_at.desc())
            .all()
        )

    @staticmethod
    def get_roadmap(db: Session, user: User, roadmap_id: int) -> Roadmap:
        roadmap = (
            db.query(Roadmap)
            .filter(Roadmap.id == roadmap_id, Roadmap.user_id == user.id)
            .first()
        )
        if not roadmap:
            raise NotFoundException("Roadmap not found")
        return roadmap

    @staticmethod
    def delete_roadmap(db: Session, user: User, roadmap_id: int) -> None:
        roadmap = RoadmapService.get_roadmap(db, user, roadmap_id)
        db.delete(roadmap)
        db.commit()
