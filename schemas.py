from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(..., min_length=1, max_length=50, description="Tên người dùng")  # Tên người dùng, bắt buộc, độ dài từ 1 đến 50 ký tự
    email: EmailStr = Field(..., description="Email của người dùng")  # Email của người dùng, bắt buộc

class UserCreate(UserBase):
    pass

class UserUpdate(UserBase):
    username: str | None = Field(None, min_length=1, max_length=50, description="Tên người dùng")  # Tên người dùng, có thể để trống, độ dài từ 1 đến 50 ký tự
    email: EmailStr | None = Field(None, description="Email của người dùng")  # Email của người dùng, có thể để trống
    image_file: str | None = Field(None, description="Tên tệp hình ảnh của người dùng")  # Tên tệp hình ảnh của người dùng, có thể để trống

class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_file: str | None
    image_path: str





# Tạo một lớp cơ sở cho các schema, kế thừa từ BaseModel của Pydantic
class PostBase(BaseModel):
    # Định nghĩa các trường dữ liệu cho schema
    # Dấu "..." trong Field(...) có nghĩa là trường này là bắt buộc, không được để trống
    title: str = Field(..., min_length=1, max_length=100, description="Tiêu đề bài viết")  # Tiêu đề bài viết, bắt buộc, độ dài từ 1 đến 100 ký tự
    content: str = Field(..., min_length=1, description="Nội dung bài viết")  # Nội dung bài viết, bắt buộc, độ dài tối thiểu 1 ký tự
    # author: str = Field(..., min_length=1, max_length=50, description="Tên tác giả")  # Tên tác giả, bắt buộc, độ dài từ 1 đến 50 ký tự
    # published: bool = Field(default=True, description="Trạng thái xuất bản của bài viết")  # Trạng thái xuất bản của bài viết, mặc định là True

    # class Config:
    #     # Cấu hình cho schema
    #     schema_extra = {
    #         "example": {
    #             "title": "FastAPI is Awesome",
    #             "content": "This framework is really easy to use and powerful.",
    #             "published": True
    #         }
    #     }

class PostCreate(PostBase):
    # Lớp PostCreate kế thừa từ PostBase, dùng để tạo bài viết mới
    user_id: int # tempprary, sẽ được thay thế bằng user_id của người dùng đăng nhập trong phần xác thực người dùng (user authentication)

class PostUpdate(PostBase):
    title: str | None = Field(None, min_length=1, max_length=100, description="Tiêu đề bài viết")  # Tiêu đề bài viết, có thể để trống, độ dài từ 1 đến 100 ký tự
    content: str | None = Field(None, min_length=1, description="Nội dung bài viết")  # Nội dung bài viết, có thể để trống, độ dài tối thiểu 1 ký tự


class PostResponse(PostBase):

    model_config = ConfigDict(from_attributes=True) # Cấu hình để Pydantic có thể tạo đối tượng từ các thuộc tính của lớp
    
    # Lớp PostResponse kế thừa từ PostBase, dùng để trả về dữ liệu bài viết
    id: int = Field(..., description="ID của bài viết")  # ID của bài viết, bắt buộc
    user_id: int
    date_posted: datetime
    author: UserResponse

    # class Config:
    #     # Cấu hình cho schema
    #     schema_extra = {
    #         "example": {
    #             "id": 1,
    #             "title": "FastAPI is Awesome",
    #             "content": "This framework is really easy to use and powerful.",
    #             "author": "John Doe",
    #             "published": True,
    #             "date_posted": "2024-06-01"
    #         }
    #     }