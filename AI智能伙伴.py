"""
AI智能伴侣 - Streamlit聊天应用

功能说明：
1. 支持多会话管理（创建、切换、删除）
2. 自定义AI伴侣的昵称和性格
3. 调用DeepSeek API实现流式对话
4. 自动保存和加载会话数据

项目结构：
- sessions/ 目录：存储所有会话的JSON文件
- 每个会话文件包含：昵称、性格、消息历史、会话ID
"""

# ==================== 1. 导入依赖库 ====================
import datetime   # 用于生成时间戳作为会话ID
import json       # 用于会话数据的JSON序列化和反序列化
import os         # 用于文件系统操作（创建目录、读写文件等）
import streamlit as st  # Streamlit框架，构建Web交互界面
from openai import OpenAI  # OpenAI客户端，调用DeepSeek API


# ==================== 2. 工具函数定义 ====================

def save_session():
    """
    保存当前会话信息到本地JSON文件

    功能：
    - 将当前会话的所有数据（昵称、性格、消息历史）持久化
    - 自动创建sessions目录（如果不存在）
    - 文件命名格式：{会话ID}.json

    存储的数据结构：
    {
        "nick_name": "伴侣昵称",
        "nature": "伴侣性格描述",
        "current_session": "会话ID",
        "messages": [{"role": "user/assistant", "content": "消息内容"}]
    }
    """
    # 只在存在有效会话时才保存
    if st.session_state.current_session:
        # 构建会话数据对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 确保sessions目录存在
        if not os.path.exists("../sessions"):
            os.mkdir("../sessions")

        # 写入JSON文件
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


def load_sessions():
    """
    加载所有已保存的会话列表

    返回：
        list: 包含所有会话ID的列表（不含.json后缀）

    示例：
        ["2026-05-14_15-30-45", "2026-05-14_16-20-10"]
    """
    session_list = []

    # 检查sessions目录是否存在
    if os.path.exists("../sessions"):
        # 遍历目录下的所有文件
        for filename in os.listdir("../sessions"):
            # 只处理JSON文件
            if filename.endswith(".json"):
                # 去掉.json后缀，提取会话ID
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list


def load_session(session_name):
    """
    从文件加载指定会话的数据到session_state

    参数：
        session_name (str): 会话ID（不含.json后缀）

    执行流程：
        1. 读取对应的JSON文件
        2. 恢复所有session_state变量（消息、昵称、性格、会话ID）
        3. 刷新页面以显示加载的数据
    """
    try:
        # 检查会话文件是否存在
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取JSON文件
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)

                # 恢复会话数据到session_state
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name

        # 刷新页面，显示加载的会话
        st.rerun()

    except Exception as e:
        # 捕获加载异常（文件损坏、格式错误等）
        st.error(f"加载会话失败: {str(e)}")


def delete_session(session_name):
    file_path = f"sessions/{session_name}.json"
    if os.path.exists(file_path):
        os.remove(file_path)
        if session_name == st.session_state.current_session:
            # 完全重置为全新会话
            st.session_state.messages = []
            st.session_state.current_session = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            # 显式重置为默认值
            st.session_state.nick_name = "邪恶大肥猫"
            st.session_state.nature = "非常坏的猫,超级会捣蛋"
            save_session()
        st.rerun()


# ==================== 3. 页面配置 ====================

# 设置Streamlit页面的基本配置
st.set_page_config(
    page_title="AI智能伴侣",           # 浏览器标签页标题
    page_icon="☠️",                    # 浏览器标签页图标
    layout="wide",                     # 页面布局：wide=宽屏模式
    initial_sidebar_state="expanded",  # 侧边栏初始状态：展开
    menu_items={                       # 右上角菜单项配置
        'Get Help': 'https://www.extremelycoolapp.com/help',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)

# 设置页面主标题
st.title("AI智能伴侣")


# ==================== 4. Session State初始化 ====================

# Session State是Streamlit的状态管理机制，用于在用户交互间保持数据
# 每次页面刷新时，只有session_state中的数据会被保留

# 初始化聊天历史记录（存储所有对话消息）
if "messages" not in st.session_state:
    st.session_state.messages = []

# 初始化AI伴侣昵称（默认值）
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "邪恶大肥猫"

# 初始化AI伴侣性格描述（默认值）
if "nature" not in st.session_state:
    st.session_state.nature = "非常坏的猫,超级会捣蛋"

# 初始化当前会话ID（使用时间戳确保唯一性）
if "current_session" not in st.session_state:
    st.session_state.current_session = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


# ==================== 5. 渲染聊天历史 ====================

# 遍历并显示所有历史消息
for message in st.session_state.messages:
    # 根据角色（user/assistant）显示消息
    with st.chat_message(message["role"]):
        st.write(message["content"])


# ==================== 6. 侧边栏功能 ====================

with st.sidebar:
    st.subheader("伴侣信息")

    # ==================== 6.1 新建会话 ====================
    if st.button("新建会话", width="stretch", icon="🪄"):
        # 先保存当前会话数据（如果有消息的话）
        save_session()

        # 只在当前会话有消息时才创建新会话（避免创建空白会话）
        if st.session_state.messages:
            # 重置消息历史
            st.session_state.messages = []

            # 生成新的会话ID
            st.session_state.current_session = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            st.session_state.nick_name = "邪恶大肥猫"  # 新增：重置昵称
            st.session_state.nature = "非常坏的猫,超级会捣蛋"  # 新增：重置性格

            # 保存新会话的初始状态
            save_session()

            # 刷新页面显示新会话
            st.rerun()

    # ==================== 6.2 会话历史列表 ====================
    st.text("会话历史")
    session_list = load_sessions()  # 加载所有会话ID

    # 遍历显示每个会话
    for session in session_list:
        # 创建两列布局：4:1比例（会话按钮 + 删除按钮）
        col1, col2 = st.columns([4, 1])

        with col1:
            # 判断是否是当前选中的会话
            is_current = (session == st.session_state.current_session)

            # 创建会话切换按钮
            if st.button(
                session,
                width="stretch",
                icon="📄",
                key=f"load_{session}",
                type="primary" if is_current else "secondary"  # 当前会话高亮显示
            ):
                load_session(session)  # 加载选中的会话
                st.rerun()

        with col2:
            # 创建删除按钮
            if st.button("", width="stretch", icon="❌️", key=f"delete_{session}"):
                delete_session(session)  # 删除该会话

    # ==================== 6.3 伴侣设置 ====================

    # 伴侣名称输入框
    # value参数：显示当前session_state的值
    # 不使用key参数：避免Streamlit记住用户的手动输入
    nick_name = st.text_input("伴侣名称", value=st.session_state.nick_name)
    if nick_name != st.session_state.nick_name:
        st.session_state.nick_name = nick_name

    # 伴侣性格输入框
    nature = st.text_area("伴侣性格", value=st.session_state.nature)
    if nature != st.session_state.nature:
        st.session_state.nature = nature


# ==================== 7. 处理用户输入与AI对话 ====================

# 创建聊天输入框，用户在此输入问题
prompt = st.chat_input("请输入你要询问的问题")

# 当用户提交消息时执行以下逻辑
if prompt:
    # ==================== 7.1 显示用户消息 ====================
    with st.chat_message("user"):
        st.write(prompt)

    # 保存用户消息到聊天记录
    st.session_state.messages.append({"role": "user", "content": prompt})

    # ==================== 7.2 创建API客户端 ====================
    client = OpenAI(
        api_key=os.environ.get('DEEPSEEK_API_KEY'),  # 从环境变量获取API密钥
        base_url="https://api.deepseek.com"           # DeepSeek API地址
    )

    # ==================== 7.3 调用DeepSeek API ====================
    try:
        with st.chat_message("assistant"):
            # 创建占位符，用于动态更新AI回复内容
            message_placeholder = st.empty()
            full_response = ""  # 累积完整的回复内容

            # 构建系统提示词（注入当前的昵称和性格设定）
            current_system_prompt = f"你的名字是{st.session_state.nick_name}，你的性格是{st.session_state.nature}"

            # 发起流式请求到DeepSeek API
            stream = client.chat.completions.create(
                model="deepseek-v4-pro",              # 使用的模型版本
                messages=[
                    {"role": "system", "content": current_system_prompt},  # 系统角色设定
                    *st.session_state.messages        # 展开所有历史消息（上下文）
                ],
                stream=True,                          # 启用流式输出（逐字返回）
                reasoning_effort="high",              # 高推理强度
                extra_body={"thinking": {"type": "enabled"}}  # 启用思考过程
            )

            # 逐块接收API返回的数据并实时更新显示
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    # 显示正在输入的视觉效果（末尾添加光标符号▌）
                    message_placeholder.markdown(full_response + "▌")

            # 显示最终完整回复（移除光标符号）
            message_placeholder.markdown(full_response)

        # 保存AI回复到聊天记录
        st.session_state.messages.append({"role": "assistant", "content": full_response})

        # 保存会话数据到文件
        save_session()

    except Exception as e:
        # 捕获并显示API调用错误
        st.error(f"调用AI服务失败: {str(e)}")
