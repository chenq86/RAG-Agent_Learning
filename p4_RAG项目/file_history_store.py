import os, json
from typing import Sequence
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
from langchain_core.chat_history import BaseChatMessageHistory

def get_history(session_id):
    return FileChatMessageHistory(session_id, storage_path="./chat_history")  #每个会话id对应一个文件，存储在./chat_history文件夹下

class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id, storage_path):
        self.session_id = session_id    #会话id
        self.storage_path = storage_path    #不同会话id存储文件，所在的文件夹路径

        #完整的文件路径 = 文件夹路径 + 会话id
        self.file_path = os.path.join(self.storage_path, self.session_id)

        #确保文件夹是存在的
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        # Sequence序列类似list，tuple
        all_messages = list(self.messages)  #已有的消息列表
        all_messages.extend(messages)  #将新消息添加到已有的消息列表中

        #将数据同步写入到本地文件中
        #类对象写入文件 -> 一堆二进制
        #为了方便，可以讲BaseMessage消息转为字典，借助json模块以json字符串写入文件
        # new_messages = []
        # for message in all_messages:
        #     d = message_to_dict(message)  #BaseMessage类对象转为字典
        #     new_messages.append(d)

        new_messages = [message_to_dict(message) for message in all_messages]  #列表推导式，BaseMessage类对象转为字典
        #将数据写入文件
        with open(self.file_path, "w", encoding = "utf-8") as f:
            json.dump(new_messages, f)  #将字典列表写入文件


    @property   #@property装饰器，将方法变为成员属性调用
    def messages(self) -> list[BaseMessage]:
        #当前文件内： list[dict]
        try:
            with open(self.file_path, "r", encoding = "utf-8") as f:
                messages_data = json.load(f)  #读取文件，得到字典列表list[dict]
                #将字典列表转为BaseMessage类对象列表
                return messages_from_dict(messages_data) #列表推导式，字典转为BaseMessage类对象

        except FileNotFoundError:
            return []


    def clear(self) -> None:
        with open(self.file_path, "w", encoding = "utf-8") as f:
            json.dump([], f)  #清空文件内容，写入空列表
