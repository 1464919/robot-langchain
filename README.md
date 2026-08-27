# Robot LangChain

基于 Streamlit、LangChain、DeepSeek 和 ChromaDB 的智能扫地机器人客服 Agent。

## 本地运行

```powershell
git clone https://github.com/1464919/robot-langchain.git
cd robot-langchain
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

编辑 `.env`，填入你自己的 `DEEPSEEK_API_KEY`，然后启动：

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

浏览器访问 `http://localhost:8501`。

## 配置

- `DEEPSEEK_API_KEY` 必填。
- 嵌入模型默认为 `sentence-transformers/all-MiniLM-L6-v2`，首次运行需下载模型。
- MySQL 可选；未配置或不可用时，应用会使用仅内存会话模式。
- 真实凭据只能放在 `.env` 中，不要提交到 Git。
