"""
在线图书管理系统 - 核心代码
包含：数据模型、API接口、业务逻辑、工具类
"""

# ============================================
# 一、数据库模型 (models.py)
# ============================================

from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Date,
    ForeignKey, BigInteger, Numeric, SmallInteger
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="用户ID")
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    email = Column(String(100), unique=True, nullable=False, index=True, comment="邮箱")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    nickname = Column(String(50), comment="昵称")
    avatar = Column(String(255), comment="头像URL")
    phone = Column(String(20), comment="手机号")
    role = Column(String(20), default="reader", comment="角色：reader/admin/super_admin")
    status = Column(SmallInteger, default=1, comment="状态：1正常 0禁用")
    max_borrow_count = Column(Integer, default=10, comment="最大借阅数")
    borrow_days = Column(Integer, default=30, comment="借阅天数")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

    borrow_records = relationship("BorrowRecord", back_populates="user")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "nickname": self.nickname,
            "avatar": self.avatar,
            "role": self.role,
            "status": self.status,
            "max_borrow_count": self.max_borrow_count,
            "borrow_days": self.borrow_days,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Category(Base):
    """图书分类模型"""
    __tablename__ = "categories"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="分类ID")
    name = Column(String(50), nullable=False, comment="分类名称")
    parent_id = Column(BigInteger, ForeignKey("categories.id"), nullable=True, comment="父分类ID")
    sort_order = Column(Integer, default=0, comment="排序")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")

    books = relationship("Book", back_populates="category")
    children = relationship("Category", remote_side=[id])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "parent_id": self.parent_id,
            "sort_order": self.sort_order,
        }


class Book(Base):
    """图书模型"""
    __tablename__ = "books"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="图书ID")
    title = Column(String(200), nullable=False, index=True, comment="书名")
    author = Column(String(100), nullable=False, index=True, comment="作者")
    isbn = Column(String(20), unique=True, index=True, comment="ISBN号")
    category_id = Column(BigInteger, ForeignKey("categories.id"), index=True, comment="分类ID")
    press = Column(String(100), comment="出版社")
    publish_date = Column(Date, comment="出版日期")
    description = Column(Text, comment="内容简介")
    cover_url = Column(String(255), comment="封面图片URL")
    pages = Column(Integer, comment="页数")
    total_copies = Column(Integer, default=0, comment="总馆藏数")
    available_copies = Column(Integer, default=0, comment="可借数量")
    status = Column(SmallInteger, default=1, comment="状态：1上架 0下架")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

    category = relationship("Category", back_populates="books")
    copies = relationship("BookCopy", back_populates="book")

    def to_dict(self, include_detail: bool = False) -> dict:
        data = {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "press": self.press,
            "cover_url": self.cover_url,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
            "status": self.status,
        }
        if include_detail:
            data.update({
                "publish_date": self.publish_date.isoformat() if self.publish_date else None,
                "description": self.description,
                "pages": self.pages,
                "created_at": self.created_at.isoformat() if self.created_at else None,
            })
        return data


class BookCopy(Base):
    """图书副本模型"""
    __tablename__ = "book_copies"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="副本ID")
    book_id = Column(BigInteger, ForeignKey("books.id"), index=True, comment="图书ID")
    barcode = Column(String(50), unique=True, nullable=False, comment="条码号")
    location = Column(String(100), comment="馆藏位置")
    status = Column(String(20), default="available", comment="状态：available借出 borrowed预约 reserved维修中")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")

    book = relationship("Book", back_populates="copies")
    borrow_records = relationship("BorrowRecord", back_populates="book_copy")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "book_id": self.book_id,
            "barcode": self.barcode,
            "location": self.location,
            "status": self.status,
        }


class BorrowRecord(Base):
    """借阅记录模型"""
    __tablename__ = "borrow_records"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="记录ID")
    user_id = Column(BigInteger, ForeignKey("users.id"), index=True, comment="用户ID")
    book_copy_id = Column(BigInteger, ForeignKey("book_copies.id"), comment="图书副本ID")
    borrow_date = Column(Date, nullable=False, comment="借阅日期")
    due_date = Column(Date, nullable=False, comment="应还日期")
    return_date = Column(Date, nullable=True, comment="实际还书日期")
    renew_count = Column(Integer, default=0, comment="续借次数")
    status = Column(String(20), default="borrowed", comment="状态：borrowed/returned/overdue")
    fine_amount = Column(Numeric(10, 2), default=0, comment="逾期罚款")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

    user = relationship("User", back_populates="borrow_records")
    book_copy = relationship("BookCopy", back_populates="borrow_records")

    def to_dict(self, include_book: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "book_copy_id": self.book_copy_id,
            "borrow_date": self.borrow_date.isoformat() if self.borrow_date else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "return_date": self.return_date.isoformat() if self.return_date else None,
            "renew_count": self.renew_count,
            "status": self.status,
            "fine_amount": float(self.fine_amount) if self.fine_amount else 0,
        }
        if include_book and self.book_copy:
            data["book"] = {
                "title": self.book_copy.book.title,
                "author": self.book_copy.book.author,
                "cover_url": self.book_copy.book.cover_url,
                "isbn": self.book_copy.book.isbn,
            }
        return data


# ============================================
# 二、数据库配置 (database.py)
# ============================================

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator


class DatabaseConfig:
    """数据库配置"""
    def __init__(self, database_url: str = "sqlite:///./library.db"):
        self.database_url = database_url
        self.engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
        )

    def create_tables(self):
        """创建所有表"""
        Base.metadata.create_all(bind=self.engine)

    def get_db(self) -> Generator:
        """获取数据库会话"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()


# ============================================
# 三、认证与安全 (auth.py)
# ============================================

from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120


class AuthService:
    """认证服务"""

    @staticmethod
    def hash_password(password: str) -> str:
        """密码哈希"""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def create_access_token(
        subject: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """创建访问令牌"""
        expire = datetime.utcnow() + (
            expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode = {"sub": str(subject), "exp": expire}
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> Optional[int]:
        """解析令牌，返回用户ID"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = int(payload.get("sub"))
            return user_id
        except (JWTError, ValueError):
            return None


# ============================================
# 四、业务服务层 (services/)
# ============================================

class UserService:
    """用户服务"""

    @staticmethod
    def register(db, username: str, email: str, password: str) -> User:
        """用户注册"""
        if db.query(User).filter(User.email == email).first():
            raise ValueError("邮箱已被注册")
        if db.query(User).filter(User.username == username).first():
            raise ValueError("用户名已被使用")

        user = User(
            username=username,
            email=email,
            password_hash=AuthService.hash_password(password),
            nickname=username,
            role="reader",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db, email: str, password: str) -> tuple[User, str]:
        """用户登录，返回用户和Token"""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise ValueError("邮箱或密码错误")
        if user.status != 1:
            raise ValueError("账号已被禁用")
        if not AuthService.verify_password(password, user.password_hash):
            raise ValueError("邮箱或密码错误")

        token = AuthService.create_access_token(user.id)
        return user, token

    @staticmethod
    def get_by_id(db, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def update_profile(db, user_id: int, data: dict) -> User:
        """更新个人信息"""
        user = UserService.get_by_id(db, user_id)
        if not user:
            raise ValueError("用户不存在")
        for key, value in data.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user


class BookService:
    """图书服务"""

    @staticmethod
    def get_book_list(
        db,
        keyword: str = None,
        category_id: int = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list, int]:
        """获取图书列表"""
        query = db.query(Book).filter(Book.status == 1)

        if keyword:
            query = query.filter(
                (Book.title.contains(keyword)) |
                (Book.author.contains(keyword)) |
                (Book.isbn.contains(keyword))
            )

        if category_id:
            query = query.filter(Book.category_id == category_id)

        total = query.count()
        books = (
            query.order_by(Book.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return books, total

    @staticmethod
    def get_by_id(db, book_id: int) -> Optional[Book]:
        """根据ID获取图书"""
        return db.query(Book).filter(Book.id == book_id).first()

    @staticmethod
    def create_book(db, data: dict) -> Book:
        """添加图书"""
        book = Book(**data)
        db.add(book)
        db.commit()
        db.refresh(book)
        return book

    @staticmethod
    def update_book(db, book_id: int, data: dict) -> Book:
        """更新图书"""
        book = BookService.get_by_id(db, book_id)
        if not book:
            raise ValueError("图书不存在")
        for key, value in data.items():
            if hasattr(book, key) and value is not None:
                setattr(book, key, value)
        db.commit()
        db.refresh(book)
        return book

    @staticmethod
    def delete_book(db, book_id: int) -> bool:
        """删除图书（逻辑删除）"""
        book = BookService.get_by_id(db, book_id)
        if not book:
            raise ValueError("图书不存在")
        book.status = 0
        db.commit()
        return True


class BorrowService:
    """借阅服务"""

    MAX_RENEW_COUNT = 2
    FINE_PER_DAY = 0.5

    @staticmethod
    def borrow_book(db, user_id: int, barcode: str) -> BorrowRecord:
        """借书"""
        user = UserService.get_by_id(db, user_id)
        if not user:
            raise ValueError("用户不存在")

        borrowed_count = (
            db.query(BorrowRecord)
            .filter(
                BorrowRecord.user_id == user_id,
                BorrowRecord.status == "borrowed"
            )
            .count()
        )
        if borrowed_count >= user.max_borrow_count:
            raise ValueError(f"已达最大借阅数：{user.max_borrow_count}")

        book_copy = (
            db.query(BookCopy)
            .filter(BookCopy.barcode == barcode)
            .first()
        )
        if not book_copy:
            raise ValueError("图书条码不存在")
        if book_copy.status != "available":
            raise ValueError("该图书当前不可借阅")

        today = date.today()
        due_date = today + timedelta(days=user.borrow_days)

        record = BorrowRecord(
            user_id=user_id,
            book_copy_id=book_copy.id,
            borrow_date=today,
            due_date=due_date,
            status="borrowed",
        )

        book_copy.status = "borrowed"
        if book_copy.book:
            book_copy.book.available_copies -= 1

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def return_book(db, barcode: str) -> BorrowRecord:
        """还书"""
        book_copy = (
            db.query(BookCopy)
            .filter(BookCopy.barcode == barcode)
            .first()
        )
        if not book_copy:
            raise ValueError("图书条码不存在")

        record = (
            db.query(BorrowRecord)
            .filter(
                BorrowRecord.book_copy_id == book_copy.id,
                BorrowRecord.status == "borrowed"
            )
            .order_by(BorrowRecord.borrow_date.desc())
            .first()
        )
        if not record:
            raise ValueError("未找到借阅记录")

        today = date.today()
        record.return_date = today
        record.status = "returned"

        if today > record.due_date:
            overdue_days = (today - record.due_date).days
            record.fine_amount = overdue_days * BorrowService.FINE_PER_DAY
            record.status = "overdue_returned"

        book_copy.status = "available"
        if book_copy.book:
            book_copy.book.available_copies += 1

        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def renew_book(db, user_id: int, record_id: int) -> BorrowRecord:
        """续借"""
        record = (
            db.query(BorrowRecord)
            .filter(
                BorrowRecord.id == record_id,
                BorrowRecord.user_id == user_id,
            )
            .first()
        )
        if not record:
            raise ValueError("借阅记录不存在")
        if record.status != "borrowed":
            raise ValueError("当前状态不可续借")
        if record.renew_count >= BorrowService.MAX_RENEW_COUNT:
            raise ValueError(f"最多续借{BorrowService.MAX_RENEW_COUNT}次")

        user = UserService.get_by_id(db, user_id)
        record.due_date = record.due_date + timedelta(days=user.borrow_days)
        record.renew_count += 1

        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def get_user_records(
        db,
        user_id: int,
        status: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list, int]:
        """获取用户借阅记录"""
        query = db.query(BorrowRecord).filter(BorrowRecord.user_id == user_id)
        if status:
            query = query.filter(BorrowRecord.status == status)

        total = query.count()
        records = (
            query.order_by(BorrowRecord.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return records, total


class StatsService:
    """统计服务"""

    @staticmethod
    def get_overview(db) -> dict:
        """获取统计总览"""
        from sqlalchemy import func

        total_books = db.query(func.count(Book.id)).filter(Book.status == 1).scalar()
        total_users = db.query(func.count(User.id)).filter(User.status == 1).scalar()
        total_borrowed = (
            db.query(func.count(BorrowRecord.id))
            .filter(BorrowRecord.status == "borrowed")
            .scalar()
        )
        total_records = db.query(func.count(BorrowRecord.id)).scalar()

        return {
            "total_books": total_books,
            "total_users": total_users,
            "current_borrowed": total_borrowed,
            "total_records": total_records,
        }

    @staticmethod
    def get_top_books(db, limit: int = 10) -> list:
        """热门图书排行"""
        from sqlalchemy import func

        results = (
            db.query(
                Book.id,
                Book.title,
                Book.author,
                Book.cover_url,
                func.count(BorrowRecord.id).label("borrow_count")
            )
            .join(BookCopy, BookCopy.book_id == Book.id)
            .join(BorrowRecord, BorrowRecord.book_copy_id == BookCopy.id)
            .group_by(Book.id)
            .order_by(func.count(BorrowRecord.id).desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "book_id": r.id,
                "title": r.title,
                "author": r.author,
                "cover_url": r.cover_url,
                "borrow_count": r.borrow_count,
            }
            for r in results
        ]


# ============================================
# 五、API接口 (routers/)
# ============================================

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

auth_router = APIRouter(prefix="/api/auth", tags=["认证"])
book_router = APIRouter(prefix="/api/books", tags=["图书"])
borrow_router = APIRouter(prefix="/api/borrows", tags=["借阅"])
user_router = APIRouter(prefix="/api/users", tags=["用户"])
stats_router = APIRouter(prefix="/api/stats", tags=["统计"])


# ---- Pydantic 数据模型 ----

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=6, max_length=50)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class BookCreateRequest(BaseModel):
    title: str
    author: str
    isbn: Optional[str] = None
    category_id: Optional[int] = None
    press: Optional[str] = None
    description: Optional[str] = None
    total_copies: int = 1


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int


# ---- 认证接口 ----

@auth_router.post("/register", response_model=TokenResponse)
def register(request: RegisterRequest, db=Depends(lambda: next(db_config.get_db()))):
    """用户注册"""
    try:
        user = UserService.register(
            db, request.username, request.email, request.password
        )
        token = AuthService.create_access_token(user.id)
        return TokenResponse(access_token=token, user=user.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@auth_router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db=Depends(lambda: next(db_config.get_db()))):
    """用户登录"""
    try:
        user, token = UserService.login(db, request.email, request.password)
        return TokenResponse(access_token=token, user=user.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---- 图书接口 ----

@book_router.get("")
def list_books(
    keyword: Optional[str] = None,
    category_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db=Depends(lambda: next(db_config.get_db())),
):
    """图书列表"""
    books, total = BookService.get_book_list(
        db, keyword, category_id, page, page_size
    )
    return {
        "items": [b.to_dict() for b in books],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@book_router.get("/{book_id}")
def get_book(book_id: int, db=Depends(lambda: next(db_config.get_db()))):
    """图书详情"""
    book = BookService.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    return book.to_dict(include_detail=True)


@book_router.post("")
def create_book(
    request: BookCreateRequest,
    db=Depends(lambda: next(db_config.get_db())),
):
    """添加图书（管理员）"""
    book = BookService.create_book(db, request.dict())
    return book.to_dict()


# ---- 借阅接口 ----

@borrow_router.post("/borrow")
def borrow_book(
    barcode: str,
    user_id: int = 1,
    db=Depends(lambda: next(db_config.get_db())),
):
    """借书"""
    try:
        record = BorrowService.borrow_book(db, user_id, barcode)
        return record.to_dict(include_book=True)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@borrow_router.post("/return")
def return_book(
    barcode: str,
    db=Depends(lambda: next(db_config.get_db())),
):
    """还书"""
    try:
        record = BorrowService.return_book(db, barcode)
        return record.to_dict(include_book=True)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@borrow_router.get("/my")
def my_borrows(
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: int = 1,
    db=Depends(lambda: next(db_config.get_db())),
):
    """我的借阅记录"""
    records, total = BorrowService.get_user_records(
        db, user_id, status, page, page_size
    )
    return {
        "items": [r.to_dict(include_book=True) for r in records],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


# ---- 统计接口 ----

@stats_router.get("/overview")
def stats_overview(db=Depends(lambda: next(db_config.get_db()))):
    """统计总览"""
    return StatsService.get_overview(db)


@stats_router.get("/top-books")
def top_books(limit: int = 10, db=Depends(lambda: next(db_config.get_db()))):
    """热门图书排行"""
    return StatsService.get_top_books(db, limit)


# ============================================
# 六、工具函数 (utils.py)
# ============================================

import re
import hashlib
import random
import string


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def generate_random_string(length: int = 8) -> str:
    """生成随机字符串"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def md5_hash(text: str) -> str:
    """MD5哈希"""
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def paginate_query(query, page: int, page_size: int) -> tuple:
    """分页查询辅助函数"""
    total = query.count()
    items = (
        query.offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


# ============================================
# 七、应用入口 (main.py)
# ============================================

db_config = DatabaseConfig("sqlite:///./library.db")


def create_app():
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware

    app = FastAPI(title="在线图书管理系统", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    db_config.create_tables()

    app.include_router(auth_router)
    app.include_router(book_router)
    app.include_router(borrow_router)
    app.include_router(user_router)
    app.include_router(stats_router)

    @app.get("/")
    def root():
        return {"message": "在线图书管理系统 API", "version": "1.0.0"}

    return app


if __name__ == "__main__":
    import uvicorn
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)
