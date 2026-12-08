from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) # nullable=False có nghĩa là trường này không được để trống, unique=True có nghĩa là giá trị của trường này phải là duy nhất trong bảng
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    image_file: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        default=None,
    )

    posts: Mapped[list[Post]] = relationship(back_populates="author", cascade="all, delete-orphan") # cascade="all, delete-orphan" có nghĩa là khi một người dùng bị xóa, tất cả các bài viết của người dùng đó cũng sẽ bị xóa.
    # có thể thấy Post được sử dụng trước khi được định nghĩa, nhưng điều này không gây ra lỗi vì chúng ta đã sử dụng from __future__ import annotations, nhưng đối với Python 3.14 trở lên, chúng ta không cần phải sử dụng from __future__ import annotations nữa, vì Python 3.14 đã hỗ trợ forward reference một cách tự nhiên.
    # cho phép chúng ta sử dụng các kiểu dữ liệu chưa được định nghĩa tại thời điểm viết mã. Điều này giúp tránh lỗi khi các lớp tham chiếu lẫn nhau. (forward reference)

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f"/media/profile_pics/{self.image_file}"
        return "/static/profile_pics/default.jpg"


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    date_posted: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    author: Mapped[User] = relationship(back_populates="posts")