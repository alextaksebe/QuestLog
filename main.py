from fastapi import FastAPI, Request, Form, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse
from starlette.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from database import SessionLocal
from sqlalchemy.orm import Session
from models import User, Quest, Category
from passlib.hash import bcrypt
from dotenv import load_dotenv
from schemas import UserCreate, UserLogin, AddQuest, EditQuest
import os

templates = Jinja2Templates(directory="templates")

app = FastAPI()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY
)

app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/",
         summary="Главная страница",
         description="Выводит на экран главную страницу"
         )
def home(request:Request):
    return templates.TemplateResponse(
        request = request,
        name = "index.html",
    )

@app.get("/registration",
         summary="Страница регистрации",
         description="По кнопке \"регистрация\" пользователь попадет сюда"
         )
def registration(request:Request):
    return templates.TemplateResponse(
        request = request,
        name = "register.html"
    )

@app.get("/dashboard/",
         summary="Страница квестов для пользователя",
         description="Собирает данные из бд по юзеру и выводит на страницу"
         )
def dashboard_user(
        request: Request,
        edit: int | None = None,
        db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    user = db.query(User).filter(User.id == user_id).first()
    quests = db.query(Quest).filter(Quest.user_id == user_id, Quest.is_done==False).all()
    categories = db.query(Category).filter(Category.user_id == user_id).all()

    active_quests = db.query(Quest).filter(Quest.user_id == user_id, Quest.is_done == False).count()
    completed_quests = db.query(Quest).filter(Quest.user_id == user_id, Quest.is_done == True).count()

    return templates.TemplateResponse(
        request = request,
        name = "tracker.html",
        context={"request": request,
                 "user_id": user_id,
                 "username": user.username,
                 "level": user.level,
                 "user_xp": user.xp,
                 "quests": quests,
                 "categories": categories,
                 "active_quests": active_quests,
                 "completed_quests": completed_quests,
                 "user_required_xp": user.required_xp,
                 "editing_quest_id": edit,
        },
    )

@app.post("/register",
          summary="Регистрация пользователя",
          description="Создаёт нового пользователя"
          )
def register_user(
        user : UserCreate = Depends(UserCreate.as_form),
        db: Session = Depends(get_db)
):

    if user.password != user.confirm_password:
        return JSONResponse(
            content={"message": "Passwords do not match"},
            status_code=400
        )

    password_hash = bcrypt.hash(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        password=password_hash
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return RedirectResponse(
        url=f"/",
        status_code=303)

@app.post("/login",
          summary="Авторизация существующего пользователя",
          description="Идентифицирует пользователя"
          )
def login_user(
        request: Request,
        user : UserLogin = Depends(UserLogin.as_form),
        db: Session = Depends(get_db)
):
    user_exist = db.query(User).filter(User.email == user.email).first()

    if not user_exist:
        return JSONResponse(
            content={"message": "Wrong email or password"},
            status_code=401
        )

    is_correct = bcrypt.verify(user.password, user_exist.password)

    if not is_correct:
        return JSONResponse(
            content={"message": "Wrong email or password"},
            status_code=401
        )

    request.session["user_id"] = user_exist.id

    return RedirectResponse(
        url=f"/dashboard/",
        status_code=303)

@app.post("/add_quest",
          summary="Добавить квест",
          description="Добавляет новый квест для текущего пользователя"
          )
def add_quest(
        request: Request,
        quest: AddQuest = Depends(AddQuest.as_form),
        db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    xp_map = {
        "easy": 10,
        "medium": 25,
        "hard": 50
    }

    reward_xp = xp_map[quest.difficulty]

    new_quest = Quest(
        title = quest.title,
        description = quest.description,
        difficulty = quest.difficulty,
        reward_xp = reward_xp,
        user_id = user_id,
        category_id = quest.category_quest,
    )

    db.add(new_quest)
    db.commit()
    db.refresh(new_quest)

    return RedirectResponse(
        url=f"/dashboard/",
        status_code=303)

@app.post("/category_actions",
          summary="Действия с категорией",
          description="Доступны операции \"добавить категорию\", \"удалить категорию\""
          )
def category_actions(
        request: Request,
        category_name: str = Form(None),
        category_quest: int = Form(None),
        action: str = Form(...),
        db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    category = db.query(Category).filter(Category.id == category_quest).first()
    quests = db.query(Quest).filter(Quest.category_id == category_quest).all()

    if action == "add_category":
        new_category = Category(
            name = category_name,
            user_id = user_id,
        )

        db.add(new_category)
        db.commit()
        db.refresh(new_category)

    if action == "delete_category":
        for quest in quests:
            quest.category_id = None

        db.delete(category)
        db.commit()

    return RedirectResponse(
        url=f"/dashboard/",
        status_code=303)

@app.post("/quest_actions",
          summary="Действия с квестом",
          description="Доступны операции \"завершить квест\", \"редактировать квест\", \"удалить квест\""
          )
def quest_action(
    quest_id: int = Form(...),
    action: str = Form(...),
    db: Session = Depends(get_db),
):
    quest = db.query(Quest).filter(Quest.id == quest_id).first()
    user = db.query(User).filter(User.id == quest.user_id).first()
    category = db.query(Category).filter(Category.id == quest.category_id).first()

    if action == "complete_quest":
        quest.is_done = True
        user.xp += quest.reward_xp
        category.xp += quest.reward_xp

        user.required_xp = user.level * 100

        if user.xp >= user.required_xp:
            user.level+=1
            user.xp -= user.required_xp

        if category.xp >= category.required_xp:
            category.level+=1
            category.xp -= category.required_xp

        category.required_xp = category.level * 100

        db.commit()


    if action == "edit_quest":
        return RedirectResponse(
            url=f"/dashboard/?edit={quest.id}",
            status_code=303
        )

    if action == "delete_quest":
        db.delete(quest)
        db.commit()

    return RedirectResponse(
        url=f"/dashboard/",
        status_code=303)

@app.post("/save_quest",
          summary="Действия на форме редактирования квеста",
          description="Доступны операции \"сохранить изменения\", \"отмена\""
)
def edit_quest(
    quest_id: int = Form(...),
    action: str = Form(...),
    editQuest: EditQuest = Depends(EditQuest.as_form),
    db: Session = Depends(get_db),

):
    quest = db.query(Quest).filter(Quest.id == quest_id).first()

    allowed_difficulties = ["easy", "medium", "hard"]
    if editQuest.difficulty not in allowed_difficulties:
        return {"error": "Invalid difficulty"}

    xp_map = {
        "easy": 10,
        "medium": 25,
        "hard": 50
    }

    reward_xp = xp_map[editQuest.difficulty]

    if action == "save_changes":

        quest.title = editQuest.title
        quest.description = editQuest.description
        quest.difficulty = editQuest.difficulty
        quest.category_id = editQuest.category_quest
        quest.reward_xp = reward_xp
        db.commit()

    elif action == "exit":
        pass

    return RedirectResponse(
        url=f"/dashboard/",
        status_code=303)

@app.post("/logout",
          summary="Выход",
          description="Завершение текущей сессии"
)
def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/",
        status_code=303
    )