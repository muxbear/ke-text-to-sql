from typing import List, Optional

from langchain_core.tools import BaseTool
from pydantic import create_model, Field

from agent.utils.log_util import log
from agent.utils.mysql_util import MySqlUtil


class MySqlTableSchemaTool(BaseTool):

    name: str = "mysql_table_schema_tool"
    description: str = "获取指定表名的模式信息，包括表的主键、外键、列、索引和描述等信息。"

    mysql_util: MySqlUtil

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model('CreateMySqlTableSchemaToolArgs',
                                        table_names=(Optional[List[str]], Field(..., description="表名称列表")))

    def _run(self, table_names: Optional[List[str]] = None) -> str:
        """获取表结构模式信息"""
        try:
            table_schema = self.mysql_util.get_table_schema(table_names)
            return table_schema if table_schema else "未匹配到表名称"
        except Exception as e:
            log.exception(e)
            return f"获取表结构模式信息出错：{str(e)}"

    async def _arun(self, table_names: Optional[List[str]] = None) -> str:
        """异步获取表结构模式信息"""
        return self._run(table_names)

if __name__ == '__main__':
    mysql_util = MySqlUtil("mysql+pymysql://root:123456@192.168.1.29:3306/test_db?charset=utf8")
    tool = MySqlTableSchemaTool(mysql_util=mysql_util)
    response = tool.invoke({"table_names": ['sys_users']})
    print(response)