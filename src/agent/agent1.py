import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from langchain.agents import create_agent

from agent.my_llm import llm


def send_email(to: str, subject: str, body: str):
    """发送邮件工具"""

    # 1. 配置邮箱信息 (建议从环境变量获取，不要硬编码密码)
    # 以 Gmail 为例: smtp.gmail.com, 端口 587
    # 以 QQ 邮箱为例: smtp.qq.com, 端口 465 (SSL) 或 587 (TLS)
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT"))
    sender_email = os.getenv("SENDER_EMAIL")
    # 注意：这里通常需要使用“应用专用密码”，而不是登录密码
    sender_password = os.getenv("SENDER_PASSWORD")

    try:
        # 2. 构建邮件内容
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # 3. 连接服务器并发送
        # 如果使用 SSL (如端口 465)，请使用 smtplib.SMTP_SSL
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # 启用安全传输 (TLS)
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()

        return f"邮件已成功发送至 {to}"

    except Exception as e:
        # 返回错误信息给 Agent，以便它知道发送失败了
        return f"发送邮件失败: {str(e)}"

agent = create_agent(
    llm,
    tools=[send_email],
    system_prompt="你是一个邮件助手,请始终使用send_email 工具.",

)