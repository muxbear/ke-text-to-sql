# 定义简单工具
from datetime import datetime
from langchain_core.tools import tool

@tool
def add(a: int, b: int) -> int:
    """计算两个整数的和。

    Args:
        a: 第一个整数
        b: 第二隔整数

    Returns:
        返回两个整数相加之和
    """
    return a + b

@tool
def get_time():
    """
    查询当前日期和时间

    Returns:
        当前的日期和时间
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
