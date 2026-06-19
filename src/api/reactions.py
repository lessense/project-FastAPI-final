from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.database import get_db
from src.infrastructure.sqlite.models.reaction import Reaction
from src.infrastructure.sqlite.models.posts import Post
from src.core.security import get_current_user
from src.infrastructure.sqlite.models.users import User

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/{post_id}/react/")
async def add_reaction(
        post_id: int,
        emoji: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    # Всегда создаём новую реакцию
    reaction = Reaction(post_id=post_id, user_id=current_user.id, emoji=emoji)
    db.add(reaction)
    db.commit()

    return {"message": f"Реакция '{emoji}' добавлена"}


@router.get("/{post_id}/reactions/")
async def get_reactions(post_id: int, db: Session = Depends(get_db)):
    reactions = db.query(Reaction).filter(Reaction.post_id == post_id).all()
    result = {}
    for r in reactions:
        result[r.emoji] = result.get(r.emoji, 0) + 1
    return result


@router.delete("/{post_id}/react/")
async def remove_reaction(
        post_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    reaction = db.query(Reaction).filter(
        Reaction.post_id == post_id,
        Reaction.user_id == current_user.id
    ).first()
    if not reaction:
        raise HTTPException(status_code=404, detail="Реакция не найдена")
    db.delete(reaction)
    db.commit()
    return {"message": "Реакция удалена"}
