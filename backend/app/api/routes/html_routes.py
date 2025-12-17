from fastapi import APIRouter, Request, Form, HTTPException, Depends, Cookie
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from backend.app.core.database import get_db
from backend.app.core.security import verify_password, get_password_hash
from backend.app.crud.post import post as crud_post
from backend.app.crud.user import user as crud_user
from backend.app.crud.category import category as crud_category
from backend.app.crud.comment import comment as crud_comment
from backend.app.schemas.post import PostCreate, PostUpdate
from backend.app.schemas.comment import CommentCreate
from backend.app.models.user import User
from backend.app.api.dependencies import get_current_user_optional, sessions_db
from backend.app.core.cache import cache
from backend.app.core.rbac import is_admin, is_owner_or_admin, require_owner_or_admin

router = APIRouter()
templates = Jinja2Templates(directory="backend/app/templates")

@router.get("/")
async def read_root(
    request: Request, 
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None),
    page: int = 1,
    per_page: int = 10
):
    current_user = get_current_user_optional(request, session_id, db)
    
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 50:
        per_page = 10
    
    skip = (page - 1) * per_page
    total_posts = len(crud_post.get_multi(db, limit=10000))
    total_pages = (total_posts + per_page - 1) // per_page
    
    posts = crud_post.get_multi(db, skip=skip, limit=per_page)
    
    posts_formatted = []
    for post in posts:
        post_dict = {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "author_id": post.author_id,
            "created_at": post.created_at.isoformat() if post.created_at else "",
            "updated_at": post.updated_at.isoformat() if post.updated_at else "",
            "author_name": post.author.login if post.author else "Unknown",
            "formatted_date": post.created_at.strftime("%d.%m.%Y %H:%M") if post.created_at else ""
        }
        posts_formatted.append(post_dict)
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "posts": posts_formatted,
        "users": crud_user.get_multi(db),
        "categories": crud_category.get_multi(db),
        "current_user": current_user,
        "users_count": len(crud_user.get_multi(db, limit=1000)),
        "posts_count": total_posts,
        "page": page,
        "total_pages": total_pages,
        "per_page": per_page
    })

@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login_user(
    request: Request,
    login: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    login_clean = login.strip() if login else login
    password_clean = password.strip() if password else password
    
    user = None
    if "@" in login_clean:
        user = crud_user.get_by_email(db, email=login_clean)
    else:
        user = crud_user.get_by_login(db, login=login_clean)
    
    if not user:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Неверный логин или пароль"
        })
    
    if not verify_password(password_clean, user.hashed_password):
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Неверный логин или пароль"
        })
    
    session_id = str(uuid.uuid4())
    sessions_db[session_id] = user.id
    
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key="session_id", 
        value=session_id, 
        httponly=True,
        samesite="Lax",
        max_age=86400 * 7,
        path="/"
    )
    return response

@router.get("/logout")
async def logout(
    request: Request,
    session_id: Optional[str] = Cookie(None)
):
    if session_id and session_id in sessions_db:
        del sessions_db[session_id]
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="session_id", samesite="Lax")
    return response

@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register")
async def register_user(
    request: Request,
    email: str = Form(...),
    login: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    errors = []
    
    if not email or not email.strip():
        errors.append("Email обязателен для заполнения")
    elif "@" not in email or "." not in email.split("@")[1]:
        errors.append("Некорректный формат email")
    
    if not login or not login.strip():
        errors.append("Логин обязателен для заполнения")
    elif len(login.strip()) < 3:
        errors.append("Логин должен содержать не менее 3 символов")
    elif len(login.strip()) > 50:
        errors.append("Логин не должен превышать 50 символов")
    elif not login.strip().replace("_", "").replace("-", "").isalnum():
        errors.append("Логин может содержать только буквы, цифры, дефис и подчеркивание")
    
    if not password:
        errors.append("Пароль обязателен для заполнения")
    elif len(password) < 6:
        errors.append("Пароль должен быть не менее 6 символов")
    elif len(password) > 100:
        errors.append("Пароль не должен превышать 100 символов")
    
    if password != confirm_password:
        errors.append("Пароли не совпадают")
    
    if errors:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "; ".join(errors),
            "email": email,
            "login": login
        })
    
    try:
        existing_user = crud_user.get_by_email(db, email=email)
        if existing_user:
            return templates.TemplateResponse("register.html", {
                "request": request,
                "error": "Пользователь с таким email уже существует",
                "email": email,
                "login": login
            })
        
        existing_login = crud_user.get_by_login(db, login=login)
        if existing_login:
            return templates.TemplateResponse("register.html", {
                "request": request,
                "error": "Пользователь с таким логином уже существует",
                "email": email,
                "login": login
            })
        
        from backend.app.schemas.user import UserCreate
        user_data = UserCreate(email=email.strip(), login=login.strip(), password=password.strip())
        user = crud_user.create(db, obj_in=user_data)
        
        session_id = str(uuid.uuid4())
        sessions_db[session_id] = user.id
        
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(
            key="session_id", 
            value=session_id, 
            httponly=True,
            samesite="Lax",
            max_age=86400 * 7,
            path="/"
        )
        return response
    except Exception as e:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": f"Ошибка при регистрации: {str(e)}",
            "email": email,
            "login": login
        })
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": f"Ошибка при регистрации: {str(e)}",
            "email": email,
            "login": login
        })

@router.get("/posts/create")
async def create_post_page(
    request: Request, 
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    return templates.TemplateResponse(
        "create_post.html", {
            "request": request, 
            "current_user": current_user,
            "users": crud_user.get_multi(db),
            "categories": crud_category.get_multi(db)
        }
    )

@router.post("/posts/create")
async def create_post_form(
    request: Request,
    title: str = Form(...), 
    content: str = Form(...),
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    errors = []
    
    if not title or not title.strip():
        errors.append("Заголовок обязателен для заполнения")
    elif len(title.strip()) < 1:
        errors.append("Заголовок не может быть пустым")
    elif len(title.strip()) > 200:
        errors.append("Заголовок не должен превышать 200 символов")
    
    if not content or not content.strip():
        errors.append("Содержание поста обязательно для заполнения")
    elif len(content.strip()) < 1:
        errors.append("Содержание поста не может быть пустым")
    elif len(content.strip()) > 10000:
        errors.append("Содержание поста не должно превышать 10000 символов")
    
    if errors:
        return templates.TemplateResponse("create_post.html", {
            "request": request,
            "current_user": current_user,
            "error": "; ".join(errors),
            "title": title,
            "content": content,
            "users": crud_user.get_multi(db),
            "categories": crud_category.get_multi(db)
        })
    
    try:
        from backend.app.schemas.post import PostCreate
        post_data = PostCreate(title=title.strip(), content=content.strip())
        post = crud_post.create_with_author(db, obj_in=post_data, author_id=current_user.id)
        
        return RedirectResponse(url=f"/posts/{post.id}", status_code=303)
    except Exception as e:
        return templates.TemplateResponse("create_post.html", {
            "request": request,
            "current_user": current_user,
            "error": f"Ошибка при создании поста: {str(e)}",
            "title": title,
            "content": content,
            "users": crud_user.get_multi(db),
            "categories": crud_category.get_multi(db)
        })

@router.get("/posts/edit/{post_id}")
async def edit_post_page(
    request: Request, 
    post_id: int, 
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    post = crud_post.get(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    
    require_owner_or_admin(current_user, post.author_id)
    
    post_dict = {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "author_id": post.author_id,
        "created_at": post.created_at.isoformat() if post.created_at else "",
        "updated_at": post.updated_at.isoformat() if post.updated_at else "",
    }
    
    return templates.TemplateResponse(
        "edit_post.html",
        {"request": request, "post": post_dict, "current_user": current_user}
    )

@router.post("/posts/edit/{post_id}")
async def edit_post_form(
    request: Request,
    post_id: int, 
    title: str = Form(...), 
    content: str = Form(...),
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    post = crud_post.get(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    
    require_owner_or_admin(current_user, post.author_id)
    
    post_update = PostUpdate(title=title.strip(), content=content.strip())
    crud_post.update(db, db_obj=post, obj_in=post_update)
    
    cache.clear()
    
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)

@router.get("/posts/{post_id}")
async def read_post_page(
    request: Request, 
    post_id: int, 
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    post = crud_post.get_with_author(db, post_id=post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    
    comments = crud_comment.get_by_post(db, post_id=post_id)
    
    comments_formatted = []
    for comment in comments:
        comment_dict = {
            "id": comment.id,
            "content": comment.content,
            "created_at": comment.created_at.isoformat() if comment.created_at else "",
            "author_name": comment.user.login if comment.user else "Unknown",
            "formatted_date": comment.created_at.strftime("%d.%m.%Y %H:%M") if comment.created_at else ""
        }
        comments_formatted.append(comment_dict)
    
    is_favorite = False
    user_rating = None
    avg_rating = 0.0
    rating_count = 0
    
    if current_user:
        from backend.app.models.favorite import Favorite
        favorite = db.query(Favorite).filter(
            Favorite.user_id == current_user.id,
            Favorite.post_id == post_id
        ).first()
        is_favorite = favorite is not None
        
        from backend.app.models.rating import Rating
        user_rating_obj = db.query(Rating).filter(
            Rating.user_id == current_user.id,
            Rating.post_id == post_id
        ).first()
        if user_rating_obj:
            user_rating = user_rating_obj.value
        
        ratings = db.query(Rating).filter(Rating.post_id == post_id).all()
        if ratings:
            rating_count = len(ratings)
            avg_rating = sum(r.value for r in ratings) / rating_count
    
    post_dict = {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "author_id": post.author_id,
        "created_at": post.created_at.isoformat() if post.created_at else "",
        "updated_at": post.updated_at.isoformat() if post.updated_at else "",
        "author_name": post.author.login if post.author else "Unknown",
        "formatted_date": post.created_at.strftime("%d.%m.%Y %H:%M") if post.created_at else "",
        "categories": post.categories if hasattr(post, 'categories') else []
    }
    
    return templates.TemplateResponse(
        "post.html", {
            "request": request, 
            "post": post_dict, 
            "author_name": post.author.login if post.author else "Unknown",
            "comments": comments_formatted,
            "current_user": current_user,
            "users": crud_user.get_multi(db),
            "is_favorite": is_favorite,
            "user_rating": user_rating,
            "avg_rating": round(avg_rating, 1),
            "rating_count": rating_count
        }
    )

@router.post("/posts/{post_id}/comments")
async def add_comment(
    request: Request,
    post_id: int,
    content: str = Form(...),
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    post = crud_post.get(db, post_id)
    if not post:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_title": "Пост не найден",
            "error_message": f"Пост с ID {post_id} не существует.",
            "current_user": current_user
        }, status_code=404)
    
    if not content or not content.strip():
        return RedirectResponse(url=f"/posts/{post_id}?error=Комментарий не может быть пустым", status_code=303)
    
    if len(content.strip()) > 2000:
        return RedirectResponse(url=f"/posts/{post_id}?error=Комментарий не должен превышать 2000 символов", status_code=303)
    
    try:
        from backend.app.models.comment import Comment
        comment = Comment(content=content.strip(), post_id=post_id, user_id=current_user.id)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        
        return RedirectResponse(url=f"/posts/{post_id}", status_code=303)
    except Exception as e:
        return RedirectResponse(url=f"/posts/{post_id}?error=Ошибка при добавлении комментария: {str(e)}", status_code=303)

@router.post("/posts/{post_id}/delete")
async def delete_post(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    post = crud_post.get(db, post_id)
    if not post:
        return RedirectResponse(url="/?error=Пост не найден", status_code=303)
    
    require_owner_or_admin(current_user, post.author_id)
    
    crud_post.remove(db, id=post_id)
    cache.clear()
    
    return RedirectResponse(url="/?message=Пост успешно удален", status_code=303)

@router.post("/comments/{comment_id}/delete")
async def delete_comment(
    request: Request,
    comment_id: int,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    from backend.app.models.comment import Comment
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        return RedirectResponse(url="/?error=Комментарий не найден", status_code=303)
    
    require_owner_or_admin(current_user, comment.user_id)
    
    post_id = comment.post_id
    db.delete(comment)
    db.commit()
    
    return RedirectResponse(url=f"/posts/{post_id}?message=Комментарий удален", status_code=303)

@router.get("/profile/edit")
async def edit_profile_page(
    request: Request,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    return templates.TemplateResponse("edit_profile.html", {
        "request": request,
        "current_user": current_user
    })

@router.post("/profile/edit")
async def edit_profile_form(
    request: Request,
    email: str = Form(...),
    login: str = Form(...),
    password: Optional[str] = Form(None),
    confirm_password: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    if len(login) < 3:
        return templates.TemplateResponse("edit_profile.html", {
            "request": request,
            "current_user": current_user,
            "error": "Имя пользователя должно содержать не менее 3 символов"
        })
    
    if password and password != confirm_password:
        return templates.TemplateResponse("edit_profile.html", {
            "request": request,
            "current_user": current_user,
            "error": "Пароли не совпадают"
        })
    
    if password and len(password) < 6:
        return templates.TemplateResponse("edit_profile.html", {
            "request": request,
            "current_user": current_user,
            "error": "Пароль должен быть не менее 6 символов"
        })
    
    existing_user = crud_user.get_by_email(db, email=email)
    if existing_user and existing_user.id != current_user.id:
        return templates.TemplateResponse("edit_profile.html", {
            "request": request,
            "current_user": current_user,
            "error": "Пользователь с таким email уже существует"
        })
    
    existing_login = crud_user.get_by_login(db, login=login)
    if existing_login and existing_login.id != current_user.id:
        return templates.TemplateResponse("edit_profile.html", {
            "request": request,
            "current_user": current_user,
            "error": "Пользователь с таким логином уже существует"
        })
    
    from backend.app.schemas.user import UserUpdate
    update_data = UserUpdate(email=email, login=login)
    if password:
        update_data.password = password
    
    crud_user.update(db, db_obj=current_user, obj_in=update_data)
    
    return templates.TemplateResponse("edit_profile.html", {
        "request": request,
        "current_user": current_user,
        "success": "Профиль успешно обновлен!"
    })

@router.get("/profile/{user_id}")
async def user_profile(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    profile_user = crud_user.get(db, user_id)
    
    if not profile_user:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_title": "Пользователь не найден",
            "error_message": f"Пользователь с ID {user_id} не существует.",
            "current_user": current_user
        }, status_code=404)
    
    user_posts = []
    for post in crud_post.get_multi(db, limit=1000):
        if post.author_id == user_id:
            post_dict = {
                "id": post.id,
                "title": post.title,
                "content": post.content,
                "created_at": post.created_at.isoformat() if post.created_at else "",
                "formatted_date": post.created_at.strftime("%d.%m.%Y %H:%M") if post.created_at else ""
            }
            user_posts.append(post_dict)
    
    from backend.app.models.comment import Comment
    user_comments = db.query(Comment).filter(Comment.user_id == user_id).all()
    comment_count = len(user_comments)
    
    comments_formatted = []
    for comment in user_comments[:20]:
        post = crud_post.get(db, comment.post_id)
        if post:
            comment_dict = {
                "id": comment.id,
                "content": comment.content,
                "post_id": comment.post_id,
                "post_title": post.title,
                "created_at": comment.created_at.isoformat() if comment.created_at else "",
                "formatted_date": comment.created_at.strftime("%d.%m.%Y %H:%M") if comment.created_at else ""
            }
            comments_formatted.append(comment_dict)
    
    return templates.TemplateResponse("profile.html", {
        "request": request,
        "profile_user": profile_user,
        "posts": user_posts,
        "post_count": len(user_posts),
        "comment_count": comment_count,
        "comments": comments_formatted,
        "current_user": current_user
    })

@router.get("/search")
async def search_posts(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    
    if not q or not q.strip():
        return RedirectResponse(url="/")
    
    query = q.strip().lower()
    cache_key = cache._make_key("search_posts", query)
    
    def get_search_results():
        posts_with_scores = crud_post.search_fulltext(db, query, limit=100)
        
        filtered_posts = []
        for score, post in posts_with_scores:
            post_dict = {
                "id": post.id,
                "title": post.title,
                "content": post.content,
                "author_id": post.author_id,
                "author_name": post.author.login if post.author else "Unknown",
                "created_at": post.created_at.isoformat() if post.created_at else "",
                "formatted_date": post.created_at.strftime("%d.%m.%Y %H:%M") if post.created_at else "",
                "relevance_score": score
            }
            filtered_posts.append(post_dict)
        return filtered_posts
    
    try:
        filtered_posts = cache.get_or_set(cache_key, get_search_results, ttl=300)
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "posts": filtered_posts,
            "users": crud_user.get_multi(db),
            "categories": crud_category.get_multi(db),
            "current_user": current_user,
            "search_query": q.strip(),
            "search_count": len(filtered_posts),
            "users_count": len(crud_user.get_multi(db, limit=1000)),
            "posts_count": len(filtered_posts)
        })
    except Exception as e:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_title": "Ошибка поиска",
            "error_message": f"Произошла ошибка при выполнении поиска: {str(e)}",
            "current_user": current_user
        })

@router.get("/users/search")
async def search_users(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    
    if not q or not q.strip():
        return templates.TemplateResponse("user_search.html", {
            "request": request,
            "users": [],
            "current_user": current_user,
            "search_query": ""
        })
    
    query = q.strip()
    search_terms = query.lower().split()
    
    try:
        from backend.app.models.user import User
        from sqlalchemy import or_, and_
        
        conditions = []
        for term in search_terms:
            term_pattern = f"%{term}%"
            conditions.append(
                or_(
                    User.login.ilike(term_pattern),
                    User.email.ilike(term_pattern)
                )
            )
        
        combined_condition = and_(*conditions) if len(conditions) > 1 else conditions[0]
        
        users_query = db.query(User).filter(combined_condition)
        
        users_with_scores = []
        for user in users_query.all():
            score = 0
            login_lower = user.login.lower()
            email_lower = user.email.lower()
            
            for term in search_terms:
                if term in login_lower:
                    score += 10
                    if login_lower.startswith(term):
                        score += 5
                if term in email_lower:
                    score += 5
                    if email_lower.startswith(term):
                        score += 2
            
            users_with_scores.append((score, user))
        
        users_with_scores.sort(key=lambda x: x[0], reverse=True)
        filtered_users = [user for score, user in users_with_scores]
        
        return templates.TemplateResponse("user_search.html", {
            "request": request,
            "users": filtered_users,
            "current_user": current_user,
            "search_query": query
        })
    except Exception as e:
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_title": "Ошибка поиска",
            "error_message": f"Произошла ошибка при поиске пользователей: {str(e)}",
            "current_user": current_user
        })

@router.post("/posts/{post_id}/favorite")
async def toggle_favorite(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    try:
        post = crud_post.get(db, post_id)
        if not post:
            return RedirectResponse(url=f"/?error=Пост не найден", status_code=303)
        
        from backend.app.models.favorite import Favorite
        existing = db.query(Favorite).filter(
            Favorite.user_id == current_user.id,
            Favorite.post_id == post_id
        ).first()
        
        if existing:
            db.delete(existing)
            db.commit()
        else:
            favorite = Favorite(user_id=current_user.id, post_id=post_id)
            db.add(favorite)
            db.commit()
        
        return RedirectResponse(url=f"/posts/{post_id}", status_code=303)
    except Exception as e:
        return RedirectResponse(url=f"/posts/{post_id}?error=Ошибка: {str(e)}", status_code=303)

@router.get("/favorites")
async def view_favorites(
    request: Request,
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    from backend.app.models.favorite import Favorite
    favorites = db.query(Favorite).filter(Favorite.user_id == current_user.id).all()
    
    favorite_posts = []
    for fav in favorites:
        post = crud_post.get(db, fav.post_id)
        if post:
            post_dict = {
                "id": post.id,
                "title": post.title,
                "content": post.content,
                "author_id": post.author_id,
                "author_name": post.author.login if post.author else "Unknown",
                "created_at": post.created_at.isoformat() if post.created_at else "",
                "formatted_date": post.created_at.strftime("%d.%m.%Y %H:%M") if post.created_at else ""
            }
            favorite_posts.append(post_dict)
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "posts": favorite_posts,
        "users": crud_user.get_multi(db),
        "categories": crud_category.get_multi(db),
        "current_user": current_user,
        "users_count": len(crud_user.get_multi(db, limit=1000)),
        "posts_count": len(favorite_posts),
        "is_favorites": True
    })

@router.post("/posts/{post_id}/rate")
async def rate_post(
    request: Request,
    post_id: int,
    value: str = Form(...),
    db: Session = Depends(get_db),
    session_id: Optional[str] = Cookie(None)
):
    current_user = get_current_user_optional(request, session_id, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    
    try:
        if not value or not value.strip():
            return RedirectResponse(url=f"/posts/{post_id}?error=Выберите оценку", status_code=303)
        
        rating_value = int(value)
        if rating_value < 1 or rating_value > 5:
            return RedirectResponse(url=f"/posts/{post_id}?error=Оценка должна быть от 1 до 5", status_code=303)
        
        post = crud_post.get(db, post_id)
        if not post:
            return RedirectResponse(url=f"/?error=Пост не найден", status_code=303)
        
        from backend.app.models.rating import Rating
        existing = db.query(Rating).filter(
            Rating.user_id == current_user.id,
            Rating.post_id == post_id
        ).first()
        
        if existing:
            existing.value = rating_value
            db.commit()
        else:
            rating = Rating(user_id=current_user.id, post_id=post_id, value=rating_value)
            db.add(rating)
            db.commit()
        
        return RedirectResponse(url=f"/posts/{post_id}", status_code=303)
    except ValueError:
        return RedirectResponse(url=f"/posts/{post_id}?error=Некорректное значение оценки", status_code=303)
    except Exception as e:
        return RedirectResponse(url=f"/posts/{post_id}?error=Ошибка: {str(e)}", status_code=303)