import os
import warnings
from utils.env_loader import require_env

# ── 必须最先执行：环境变量 & 警告过滤（在任何第三方导入之前）──

# 消除 LangChain/LangGraph 内部弃用警告
warnings.filterwarnings("ignore", module=r"langchain.*")
warnings.filterwarnings("ignore", module=r"langgraph.*")

# HuggingFace 镜像（必须在 huggingface_hub 首次 import 前设置）
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# DeepSeek API 配置：密钥只从环境变量或本地 .env 读取
DEEPSEEK_API_KEY = require_env("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2"
)

# ── 第三方导入（此时 HF_ENDPOINT 已生效）──

from abc import ABC, abstractmethod
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.language_models import BaseChatModel
from utils.config_handler import rag_conf

# ── 工厂类 ──

class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self):
        pass

class ChatModelFactory(BaseModelFactory):
    def generator(self) -> BaseChatModel:
       return ChatOpenAI(
           model=rag_conf["chat_model_name"],
           api_key=DEEPSEEK_API_KEY,
           base_url=DEEPSEEK_BASE_URL,
       )

class EmbeddingsFactory(BaseModelFactory):
    def generator(self) -> HuggingFaceEmbeddings:
       return HuggingFaceEmbeddings(
           model_name=EMBEDDING_MODEL_NAME,
       )

chat_model = ChatModelFactory().generator()
embed_model = EmbeddingsFactory().generator()
