from langchain_core.tools import BaseTool
from pydantic import create_model, Field

from agent.utils.log_util import log
from agent.utils.mysql_util import MySqlUtil


class MySqlQueryExecuteTool(BaseTool):
    """执行 MySql 的查询语句"""

    name: str = "mysql_query_execute_tool"
    description: str = "接收用户输入的 mysql 查询语句，执行后返回结果。"

    mysql_util: MySqlUtil

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.args_schema = create_model("MySqlQueryExecuteToolArgs", query=(str, Field(..., description="需要执行的 mysql 查询语句")))

    def _run(self, query):
        """执行 MySql 查询语句"""
        try:
            return self.mysql_util.execute_query(query)
        except Exception as e:
            log.exception(e)
            return f"执行 mysql 查询语句报错：{str(e)}"

if __name__ == "__main__":
    mysql_util = MySqlUtil("mysql+pymysql://root:123456@192.168.1.29:3306/test_db?charset=utf8")
    tool = MySqlQueryExecuteTool(mysql_util=mysql_util)
    response = tool.invoke({'query': 'SELECT * FROM sys_users'})
    print(response)
