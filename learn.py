from pydantic import BaseModel, Field
import os
import sys
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser

# Đảm bảo in tiếng Việt không bị lỗi font trên console Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

class Transaction(BaseModel):
    transaction_name: str = Field(description="Tên giao dịch")
    amount: str = Field(description="Số tiền giao dịch")
    category: str = Field(description="Danh mục giao dịch (chi hay thu)")
    
parser = JsonOutputParser(pydantic_object=Transaction)

# Sử dụng NVIDIA Nemotron 3.5 Lightning (Model miễn phí đang hoạt động trên OpenRouter)
model = init_chat_model(
    model="nvidia/nemotron-3.5-lightning:free",
    model_provider="openai",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0,
    timeout=60,      # Tăng thời gian chờ lên 60 giây
    max_retries=3, # Tự động thử lại tối đa 3 lần nếu gặp lỗi 504/429
)

prompt = ChatPromptTemplate.from_template(
    "Bạn là trợ lý tài chính. Trả lời ngắn gọn: {question}"
)

chain = prompt | model | StrOutputParser()

for chunk in chain.stream({"question": "chi tiêu cố định là gì?"}):
    print(chunk, end="", flush=True)


promptJson = ChatPromptTemplate.from_template(
    """
    Bạn là trợ lý tài chính. Nhiệm vụ của bạn là chuyển hóa văn bản thu chi thành dữ liệu có cấu trúc.
    Ví dụ:
    - Văn bản: "Tôi đã mua một chiếc laptop giá 15 triệu đồng"
    
    {format_instructions}
    
    Bây giờ, hãy phân tích câu sau: {question}
    """
).partial(format_instructions=parser.get_format_instructions())

chainJson = promptJson | model | parser
print("\n--- Kết quả JSON ---")
print(chainJson.invoke({"question": "Hôm qua tôi đã tiêu 200k tiền ăn buffet"}))
