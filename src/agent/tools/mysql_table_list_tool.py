from langchain_core.tools import BaseTool

from agent.utils.mysql_util import MySqlUtil


class MySqlTableListTool(BaseTool):

    name: str = "mysql_table_list_tool"
    description: str = "这是一个 MySQL 管理工具，可以获取 MySQL 中所有表的表信息；检测 SQL 语法是否正确；执行 SQL 语句等。"

    mysql_util: MySqlUtil

    def _run(self) -> str:
        tables_info = self.mysql_util.get_tables_with_comments()

        result = f"总共获取到了：{len(tables_info)} 张表 \n"
        for i, table_info in enumerate(tables_info):
            table_name = table_info['table_name']
            table_comment = table_info['table_comment']

            result = f"{result} \n {i + 1}：{table_name} : {table_comment}"
        return result

    async def _arun(self) -> str:
        """异步执行"""
        return self._run()

if __name__ == "__main__":
    mysql_util = MySqlUtil("mysql+pymysql://root:123456@192.168.1.29:3306/test_db?charset=utf8")
    mysql_table_list_tool = MySqlTableListTool(mysql_util = mysql_util)
    response = mysql_table_list_tool.invoke({})
    print(response)
