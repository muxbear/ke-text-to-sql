from langchain_core.tools import BaseTool
from pydantic import create_model, Field

from agent.utils.log_util import log
from agent.utils.mysql_util import MySqlUtil


class MySqlQueryCheckerTool(BaseTool):

    name: str = "mysql_query_checker_tool"
    description: str = "对 MySql 查询语句的语法进行检查。"

    mysql_util: MySqlUtil

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.args_schema = create_model("CreateMySqlQueryCheckerToolArgs", query=(str, Field(..., description="检查 MySql 的查询语句语法是否正确")))

    def _run(self, query: str) -> str:
        try:
            return self.mysql_util.validate_query(query)
        except Exception as e:
            log.exception(e)
            return f"MySql 查询语句语法错误：{str(e)}"

if __name__ == "__main__":
    mysql_util = MySqlUtil("mysql+pymysql://root:123456@192.168.1.29:3306/test_db?charset=utf8")
    tool = MySqlQueryCheckerTool(mysql_util=mysql_util)
    response = tool.invoke({"query": "select count() from sys_roles"})
    print(response)