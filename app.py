import os
import time
import warnings

# 消除 LangChain/LangGraph 内部弃用警告（非本项目问题）
warnings.filterwarnings("ignore", module=r"langchain.*")
warnings.filterwarnings("ignore", module=r"langgraph.*")

os.environ["HTTP_PROXY"] = ""
os.environ["HTTPS_PROXY"] = ""
os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""
os.environ["NO_PROXY"] = "api.deepseek.com,127.0.0.1,localhost,*"
os.environ["no_proxy"] = "api.deepseek.com,127.0.0.1,localhost,*"

import streamlit as st
import requests
requests.Session().trust_env = False

from agent.tools.react_agent import ReactAgent
from db.init_db import init_database
from db.session_service import SessionService
from utils.logger_handler import logger

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="智能扫地机器人客服",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "智能扫地机器人客服 Agent — 基于 ReAct 框架的智能客服助手",
    },
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    /* ===== 全局 ===== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .main .block-container {
        padding-top: 1.5rem;
    }

    /* ===== 侧边栏 ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 1px solid #334155;
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stCaption {
        color: #cbd5e1;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #f1f5f9;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background: #334155;
        color: #f1f5f9;
        border: 1px solid #475569;
        border-radius: 10px;
        transition: all 0.2s ease;
        font-weight: 500;
        width: 100%;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: #475569;
        border-color: #64748b;
        transform: translateY(-1px);
    }

    /* ===== 聊天消息容器 ===== */
    .chat-container {
        max-width: 900px;
        margin: 0 auto;
    }

    /* ===== 欢迎页 ===== */
    .welcome-card {
        text-align: center;
        padding: 3rem 2rem;
        max-width: 700px;
        margin: 2rem auto;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border-radius: 20px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 24px rgba(0,0,0,0.04);
    }
    .welcome-card h1 {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.5rem;
    }
    .welcome-card .subtitle {
        font-size: 1rem;
        color: #64748b;
        margin-bottom: 1.8rem;
    }
    .welcome-card .capability-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 0.6rem;
        justify-content: center;
        margin-bottom: 2rem;
    }
    .welcome-card .capability-tag {
        background: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        color: #334155;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* ===== 建议问题 ===== */
    .suggestions {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        justify-content: center;
        margin-top: 1rem;
    }
    .suggestion-chip {
        display: inline-block;
        padding: 0.55rem 1.1rem;
        background: white;
        border: 1px solid #cbd5e1;
        border-radius: 22px;
        font-size: 0.85rem;
        color: #1e293b;
        cursor: pointer;
        transition: all 0.2s ease;
        text-decoration: none;
        font-weight: 450;
    }
    .suggestion-chip:hover {
        background: #3b82f6;
        color: white;
        border-color: #3b82f6;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(59,130,246,0.25);
    }

    /* ===== 工具调用卡片 ===== */
    .tool-call-card {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        border: 1px solid #fcd34d;
        border-left: 4px solid #f59e0b;
        border-radius: 12px;
        padding: 0.8rem 1rem;
        margin: 0.4rem 0;
        font-size: 0.88rem;
        transition: all 0.2s ease;
    }
    .tool-call-card .tool-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .tool-call-card .tool-icon {
        font-size: 1.1rem;
    }
    .tool-call-card .tool-name {
        font-weight: 600;
        color: #92400e;
    }
    .tool-call-card .tool-args {
        background: #fffbeb;
        border-radius: 8px;
        padding: 0.4rem 0.6rem;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        font-size: 0.78rem;
        color: #78716c;
        margin: 0.3rem 0;
    }
    .tool-call-card .tool-result {
        background: #f0fdf4;
        border-radius: 8px;
        padding: 0.4rem 0.6rem;
        font-size: 0.82rem;
        color: #166534;
        border: 1px solid #bbf7d0;
        margin-top: 0.3rem;
        max-height: 160px;
        overflow-y: auto;
    }

    /* ===== 用户消息气泡 ===== */
    .user-bubble {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        padding: 0.8rem 1.2rem;
        border-radius: 18px 18px 4px 18px;
        max-width: 75%;
        margin-left: auto;
        margin-right: 0;
        font-weight: 450;
        box-shadow: 0 2px 8px rgba(59,130,246,0.2);
    }

    /* ===== AI 消息气泡 ===== */
    .ai-bubble {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 0.8rem 1.2rem;
        border-radius: 18px 18px 18px 4px;
        max-width: 85%;
        color: #1e293b;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }

    /* ===== 状态指示器 ===== */
    .thinking-indicator {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.6rem 1rem;
        color: #64748b;
        font-size: 0.88rem;
        font-weight: 500;
    }
    .thinking-dot {
        width: 8px;
        height: 8px;
        background: #f59e0b;
        border-radius: 50%;
        animation: pulse 1.2s infinite ease-in-out;
    }
    .thinking-dot:nth-child(2) { animation-delay: 0.2s; }
    .thinking-dot:nth-child(3) { animation-delay: 0.4s; }

    @keyframes pulse {
        0%, 80%, 100% { opacity: 0.3; transform: scale(0.7); }
        40% { opacity: 1; transform: scale(1.1); }
    }

    /* ===== 分隔线 ===== */
    .section-divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        margin: 1rem 0;
    }

    /* ===== 隐藏默认元素 ===== */
    #MainMenu, footer, header[data-testid="stHeader"] {
        display: none;
    }

    /* ===== Streamlit 原生元素覆盖 ===== */
    .stChatMessage {
        background: transparent !important;
        padding: 0.3rem 0 !important;
    }

    /* ===== 侧边栏工具列表 ===== */
    .sidebar-tool-item {
        background: #1e293b;
        border-radius: 10px;
        padding: 0.6rem 0.8rem;
        margin: 0.3rem 0;
        border: 1px solid #334155;
        transition: all 0.2s ease;
    }
    .sidebar-tool-item:hover {
        border-color: #64748b;
    }
    .sidebar-tool-item .tool-label {
        font-weight: 600;
        font-size: 0.85rem;
        color: #e2e8f0;
    }
    .sidebar-tool-item .tool-desc {
        font-size: 0.75rem;
        color: #94a3b8;
        margin-top: 0.15rem;
    }

    /* ===== 统计卡片 ===== */
    .stat-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.3rem 0;
        font-size: 0.82rem;
        color: #94a3b8;
    }
    .stat-row .stat-value {
        font-weight: 600;
        color: #e2e8f0;
    }

    /* ===== 聊天输入区域 ===== */
    .stChatInput {
        border-top: 1px solid #e2e8f0;
        padding-top: 0.8rem;
    }

    /* ===== 滚动条 ===== */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
</style>
""", unsafe_allow_html=True)

# ── Session init ────────────────────────────────────────────
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()
if "message" not in st.session_state:
    st.session_state["message"] = []
if "report_mode" not in st.session_state:
    st.session_state["report_mode"] = False
if "show_tool_calls" not in st.session_state:
    st.session_state["show_tool_calls"] = True

# ── DB 初始化 & 会话加载 ──────────────────────────────────────
if "db_available" not in st.session_state:
    st.session_state["db_available"] = False
if "active_session_id" not in st.session_state:
    st.session_state["active_session_id"] = None
if "session_list" not in st.session_state:
    st.session_state["session_list"] = []

service = SessionService()

if not st.session_state["db_available"]:
    try:
        init_database()
        st.session_state["db_available"] = True
        logger.info("MySQL数据库初始化成功")
    except Exception as e:
        logger.warning(f"数据库初始化失败，使用仅内存模式: {e}")
        st.session_state["db_available"] = False

if st.session_state["db_available"] and st.session_state["active_session_id"] is None:
    try:
        st.session_state["session_list"] = service.get_all_sessions()
        if st.session_state["session_list"]:
            st.session_state["active_session_id"] = st.session_state["session_list"][0]["id"]
            st.session_state["message"] = service.get_messages(
                st.session_state["active_session_id"]
            )
        else:
            session_id = service.create_session("新会话")
            st.session_state["active_session_id"] = session_id
            st.session_state["session_list"] = service.get_all_sessions()
    except Exception as e:
        logger.error(f"加载会话失败: {e}")
        st.session_state["db_available"] = False

# ── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    # Agent 品牌区
    st.markdown("""
    <div style="display:flex;align-items:center;gap:0.6rem;margin-bottom:0.3rem;">
        <div style="font-size:2.2rem;">🤖</div>
        <div>
            <div style="font-size:1.15rem;font-weight:700;color:#f1f5f9;">智能客服 Agent</div>
            <div style="font-size:0.75rem;color:#94a3b8;">ReAct · RAG · 工具链</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    # 模型信息
    st.markdown("### 🧠 模型信息")
    st.markdown("""
    <div style="background:#1e293b;border-radius:10px;padding:0.7rem 0.9rem;border:1px solid #334155;">
        <div class="stat-row"><span>LLM</span><span class="stat-value">DeepSeek V4</span></div>
        <div class="stat-row"><span>Embedding</span><span class="stat-value">all-MiniLM-L6-v2</span></div>
        <div class="stat-row"><span>框架</span><span class="stat-value">LangChain</span></div>
        <div class="stat-row"><span>向量库</span><span class="stat-value">ChromaDB</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # 可用工具列表
    st.markdown("### 🔧 可用工具")
    tools_info = [
        ("📚", "rag_summarize", "检索知识库文档"),
        ("🌤️", "get_weather", "获取城市天气信息"),
        ("📍", "get_user_location", "获取用户位置"),
        ("🆔", "get_user_id", "获取用户 ID"),
        ("📅", "get_current_month", "获取当前月份"),
        ("📊", "fetch_external_data", "查询用户使用记录"),
        ("📝", "fill_context_for_report", "切换报告生成模式"),
    ]
    for icon, name, desc in tools_info:
        st.markdown(f"""
        <div class="sidebar-tool-item">
            <div style="display:flex;align-items:center;gap:0.4rem;">
                <span style="font-size:1rem;">{icon}</span>
                <span class="tool-label">{name}</span>
            </div>
            <div class="tool-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # 设置
    st.markdown("### ⚙️ 设置")
    show_tool_calls = st.toggle(
        "显示工具调用过程",
        value=st.session_state["show_tool_calls"],
        help="在对话中展示 Agent 思考和调用工具的详细过程",
    )
    st.session_state["show_tool_calls"] = show_tool_calls

    report_mode = st.toggle(
        "报告生成模式",
        value=st.session_state["report_mode"],
        help="启用后将自动调用 fill_context_for_report 切换到报告模式",
    )
    st.session_state["report_mode"] = report_mode

    st.divider()

    # ── 会话管理 ──
    st.markdown("### 💬 会话管理")

    if st.session_state["db_available"]:
        if st.button("➕ 新建会话", use_container_width=True, key="new_session_btn"):
            try:
                new_id = service.create_session("新会话")
                st.session_state["active_session_id"] = new_id
                st.session_state["message"] = []
                st.session_state["agent"] = ReactAgent()
                st.session_state["session_list"] = service.get_all_sessions()
                st.rerun()
            except Exception as e:
                logger.error(f"创建会话失败: {e}")
                st.error("创建会话失败，请检查数据库连接")

        st.divider()

        # 搜索框
        search_keyword = st.text_input(
            "🔍 搜索会话",
            placeholder="输入标题关键词...",
            key="session_search",
            label_visibility="collapsed",
        )

        # 按搜索关键词过滤会话列表
        if search_keyword:
            filtered_sessions = [
                s for s in st.session_state["session_list"]
                if search_keyword.lower() in s["title"].lower()
            ]
        else:
            filtered_sessions = st.session_state["session_list"]

        if filtered_sessions:
            if search_keyword:
                st.caption(f"找到 {len(filtered_sessions)} 个匹配会话")
            for sess in filtered_sessions:
                is_active = (sess["id"] == st.session_state["active_session_id"])
                prefix = "🔵 " if is_active else "  "
                label = f"{prefix}{sess['title']}"
                display_label = label[:38] + "..." if len(label) > 38 else label

                col1, col2 = st.columns([5, 1])
                with col1:
                    if st.button(
                        display_label,
                        key=f"session_btn_{sess['id']}",
                        use_container_width=True,
                        help=f"{sess['message_count']} 条消息 | {str(sess['updated_at'])[:19]}"
                    ):
                        if not is_active:
                            st.session_state["active_session_id"] = sess["id"]
                            try:
                                st.session_state["message"] = service.get_messages(sess["id"])
                            except Exception as e:
                                logger.error(f"加载会话消息失败: {e}")
                            st.rerun()
                with col2:
                    if not is_active:
                        if st.button("🗑", key=f"del_session_{sess['id']}", help="删除此会话"):
                            try:
                                service.delete_session(sess["id"])
                                if st.session_state["active_session_id"] == sess["id"]:
                                    new_id = service.create_session("新会话")
                                    st.session_state["active_session_id"] = new_id
                                    st.session_state["message"] = []
                                st.session_state["session_list"] = service.get_all_sessions()
                                st.rerun()
                            except Exception as e:
                                logger.error(f"删除会话失败: {e}")
                                st.error("删除失败")
        else:
            if search_keyword:
                st.caption("未找到匹配的会话")
            else:
                st.caption("暂无历史会话")

        st.divider()

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 清空对话", use_container_width=True):
                try:
                    service.clear_messages(st.session_state["active_session_id"])
                    service.rename_session(st.session_state["active_session_id"], "新会话")
                    st.session_state["message"] = []
                    st.session_state["session_list"] = service.get_all_sessions()
                    st.rerun()
                except Exception as e:
                    logger.error(f"清空对话失败: {e}")
                    st.session_state["message"] = []
                    st.rerun()
        with col_b:
            if st.button("🔁 重置 Agent", use_container_width=True):
                try:
                    new_id = service.create_session("新会话")
                    st.session_state["active_session_id"] = new_id
                    st.session_state["session_list"] = service.get_all_sessions()
                except Exception:
                    pass
                st.session_state["agent"] = ReactAgent()
                st.session_state["message"] = []
                st.rerun()

        active_session = service.get_session(st.session_state["active_session_id"]) if st.session_state["db_available"] else None
        msg_count = active_session["message_count"] if active_session else len(
            [m for m in st.session_state["message"] if m["role"] == "user"]
        )
        total_sessions = len(st.session_state["session_list"])
        st.markdown(f"""
        <div class="section-divider"></div>
        <div class="stat-row"><span>💬 本轮对话轮次</span><span class="stat-value">{msg_count // 2}</span></div>
        <div class="stat-row"><span>📋 总消息数</span><span class="stat-value">{msg_count}</span></div>
        <div class="stat-row"><span>📁 历史会话数</span><span class="stat-value">{total_sessions}</span></div>
        """, unsafe_allow_html=True)

    else:
        st.warning("⚠️ 数据库未连接\n\n会话仅在当前浏览器会话中保存，刷新页面后对话将丢失。")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 清空对话", use_container_width=True):
                st.session_state["message"] = []
                st.rerun()
        with col_b:
            if st.button("🔁 重置 Agent", use_container_width=True):
                st.session_state["agent"] = ReactAgent()
                st.session_state["message"] = []
                st.rerun()
        msg_count = len([m for m in st.session_state["message"] if m["role"] == "user"])
        st.markdown(f"""
        <div class="section-divider"></div>
        <div class="stat-row"><span>💬 本轮对话轮次</span><span class="stat-value">{msg_count}</span></div>
        <div class="stat-row"><span>📋 总消息数</span><span class="stat-value">{len(st.session_state["message"])}</span></div>
        """, unsafe_allow_html=True)

# ── Helper: render tool call card ───────────────────────────
def render_tool_call(tc: dict):
    """渲染单个工具调用的卡片"""
    result_html = ""
    if tc.get("result"):
        result_text = str(tc["result"]).replace("`", "\\`").replace("$", "\\$")
        result_html = f'<div class="tool-result">{result_text}</div>'
    status = "✅ 已完成" if tc.get("result") else "⏳ 执行中..."
    st.markdown(f"""
    <div class="tool-call-card">
        <div class="tool-header">
            <span class="tool-icon">🔧</span>
            <span class="tool-name">{tc["tool"]}</span>
            <span style="margin-left:auto;font-size:0.75rem;color:#a16207;">{status}</span>
        </div>
        <div class="tool-args">参数: {tc.get("args", {})}</div>
        {result_html}
    </div>
    """, unsafe_allow_html=True)


def render_tool_calls_block(tool_calls: list):
    """渲染一组工具调用（使用 expander 折叠）"""
    if not tool_calls or not st.session_state["show_tool_calls"]:
        return
    completed = sum(1 for tc in tool_calls if tc.get("result"))
    total = len(tool_calls)
    with st.expander(
        f"🔍 Agent 推理过程 ({completed}/{total} 个工具调用)",
        expanded=(total > 0 and completed < total),
    ):
        for tc in tool_calls:
            render_tool_call(tc)


# ── Main Chat Area ──────────────────────────────────────────
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

# ── Welcome screen (when no messages) ───────────────────────
if not st.session_state["message"]:
    st.markdown("""
    <div class="welcome-card">
        <h1>🤖 智能扫地机器人客服</h1>
        <p class="subtitle">
            基于 ReAct 框架的 AI Agent，具备知识检索、天气查询、使用记录分析等能力，<br>
            为您提供专业、高效的扫地机器人咨询服务。
        </p>
        <div class="capability-grid">
            <span class="capability-tag">📚 知识库检索</span>
            <span class="capability-tag">🌤️ 天气感知</span>
            <span class="capability-tag">📊 使用记录</span>
            <span class="capability-tag">📝 报告生成</span>
            <span class="capability-tag">🔧 故障排查</span>
            <span class="capability-tag">💡 选购建议</span>
        </div>
        <p style="font-size:0.9rem;color:#64748b;font-weight:500;">👇 试试以下问题，或直接输入您的问题</p>
    </div>
    """, unsafe_allow_html=True)

    # 建议问题
    suggestions = [
        ("🛒", "我想买一台适合小户型的扫地机器人，有什么推荐？"),
        ("🔧", "扫地机器人不吸尘了怎么办？"),
        ("🌤️", "今天天气适合用扫地机器人拖地吗？"),
        ("📊", "帮我查一下我的使用记录"),
        ("📝", "根据我的使用记录生成一份月度报告"),
        ("🧹", "扫地机器人的滤网多久更换一次？"),
    ]

    cols = st.columns(3)
    for i, (icon, text) in enumerate(suggestions):
        with cols[i % 3]:
            if st.button(f"{icon} {text}", key=f"suggest_{i}", use_container_width=True):
                st.session_state["_pending_prompt"] = text
                st.rerun()

# ── Render existing messages ────────────────────────────────
for msg in st.session_state["message"]:
    with st.chat_message(msg["role"]):
        # 工具调用展示
        if msg["role"] == "assistant" and msg.get("tool_calls"):
            render_tool_calls_block(msg["tool_calls"])
        st.markdown(msg["content"], unsafe_allow_html=False)

st.markdown('</div>', unsafe_allow_html=True)

# ── Chat input ──────────────────────────────────────────────
prompt = st.chat_input(placeholder="输入您的问题，Agent 将自动调用工具为您解答...")

# 处理建议问题点击
if "_pending_prompt" in st.session_state:
    prompt = st.session_state.pop("_pending_prompt")

if prompt:
    # 1. 显示用户消息
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    # 2. 调用 Agent 流式响应
    with st.chat_message("assistant"):
        status_placeholder = st.empty()
        tool_placeholder = st.empty()
        content_placeholder = st.empty()

        tool_calls: list[dict] = []
        ai_content = ""
        current_tool: dict | None = None

        status_placeholder.markdown("""
        <div class="thinking-indicator">
            智能客服思考中&nbsp;&nbsp;
            <span class="thinking-dot"></span>
            <span class="thinking-dot"></span>
            <span class="thinking-dot"></span>
        </div>
        """, unsafe_allow_html=True)

        try:
            for event in st.session_state["agent"].excute_stream(prompt):
                if event["type"] == "tool_call":
                    # 新工具调用开始
                    current_tool = {
                        "tool": event["tool"],
                        "args": event["args"],
                        "result": None,
                    }
                    tool_calls.append(current_tool)
                    status_placeholder.markdown(f"""
                    <div class="thinking-indicator">
                        🔧 正在调用工具: <strong>{event["tool"]}</strong>&nbsp;&nbsp;
                        <span class="thinking-dot"></span>
                        <span class="thinking-dot"></span>
                        <span class="thinking-dot"></span>
                    </div>
                    """, unsafe_allow_html=True)

                    # 实时刷新工具调用展示
                    with tool_placeholder.container():
                        render_tool_calls_block(tool_calls)

                elif event["type"] == "tool_result":
                    if current_tool and current_tool["tool"] == event["tool"]:
                        current_tool["result"] = event["result"]
                    # 更新工具调用展示
                    with tool_placeholder.container():
                        render_tool_calls_block(tool_calls)
                    status_placeholder.markdown(f"""
                    <div class="thinking-indicator">
                        ✅ 工具 <strong>{event["tool"]}</strong> 调用完成，正在分析结果...
                    </div>
                    """, unsafe_allow_html=True)

                elif event["type"] == "text":
                    # AI 文本响应 — 流式输出
                    status_placeholder.empty()
                    ai_content += event["content"]
                    content_placeholder.markdown(ai_content + "▌")

            # 流式结束后 — 移除光标，最终渲染
            status_placeholder.empty()
            if tool_calls:
                with tool_placeholder.container():
                    render_tool_calls_block(tool_calls)
            content_placeholder.markdown(ai_content)

        except Exception as e:
            status_placeholder.empty()
            content_placeholder.error(f"请求处理失败: {str(e)}")
            ai_content = f"抱歉，处理您的请求时遇到了错误。请稍后重试。\n\n> 错误信息: {str(e)}"

    # 3. 保存到 session state
    st.session_state["message"].append({
        "role": "assistant",
        "content": ai_content,
        "tool_calls": tool_calls if tool_calls else None,
    })

    # 4. 持久化到 MySQL
    if st.session_state["db_available"]:
        try:
            session = service.get_session(st.session_state["active_session_id"])
            if session and session["title"] == "新会话":
                service.rename_session(
                    st.session_state["active_session_id"],
                    prompt[:50]
                )

            service.add_message(
                st.session_state["active_session_id"],
                "user", prompt, None
            )
            service.add_message(
                st.session_state["active_session_id"],
                "assistant", ai_content,
                tool_calls if tool_calls else None
            )

            st.session_state["session_list"] = service.get_all_sessions()
        except Exception as e:
            logger.error(f"保存消息到MySQL失败: {e}")

    # 5. 报告模式下触发切换
    if st.session_state["report_mode"] and prompt:
        st.info("📝 报告模式已启用，Agent 将自动调用 fill_context_for_report")

    st.rerun()
