import json
from typing import Optional, List

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError

from agent.utils.log_util import log


class MySqlUtil:

    def __init__(self, url: str):
        self.url = url

        self.engine = create_engine(url, pool_size=10)

    def get_table_names(self) -> list[str]:
        """查询数据库中所有的表名"""
        try:
            inspector = inspect(self.engine)
            return inspector.get_table_names()
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"获取表名失败：{str(e)}")

    def get_tables_with_comments(self) -> List[dict]:
        """
        获取数据库中所有表的名称和描述信息

        Returns:
            List[dict]: 一个字典列表，每个字典包含 'table_name' 和 'table_comment' 键。
        """
        try:
            # 构建查询语句，从 INFORMATION_SCHEMA.TABLES 中获取表名和注释
            query = text("""
                        SELECT TABLE_NAME, TABLE_COMMENT FROM INFORMATION_SCHEMA.TABLES
                        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_TYPE = 'BASE TABLE'
                        ORDER BY TABLE_NAME
                        """)

            with self.engine.connect() as conn:
                result = conn.execute(query)
                table_info = [{'table_name': row[0], 'table_comment': row[1]} for row in result]
                return table_info
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"获取表名以及描述信息失败：{str(e)}")

    def get_table_schema(self, table_names: Optional[List[str]] = None) -> str:
        """
        获取指定表的模式信息（包含字段注释）

        Args:
            table_names: 表名称列表；如果为 None 则获取所有表
        """

        try:
            inspector = inspect(self.engine)
            schema_info = []

            tables_to_process  = table_names if table_names else self.get_table_names()
            for table_name in tables_to_process:
                # 获取表结构信息
                columns = inspector.get_columns(table_name)
                # 使用 get_pk_constraint 替代已弃用的 get_primary_keys
                pk_constraint = inspector.get_pk_constraint(table_name) # 获取所有的约束
                primary_keys = pk_constraint['constrained_columns'] if pk_constraint else []
                foreign_keys = inspector.get_foreign_keys(table_name) # 获取所有的外键
                indexes = inspector.get_indexes(table_name)

                # 构建表模式描述
                table_schema = f"表名：{table_name}"
                table_schema += "列信息：\n"
                for column in columns:
                    # 检查该列是否在主键列表中
                    pk_indicator = "（主键）" if column['name'] in primary_keys else ""
                    # 获取字段注释，如果不存在则显示“无注释”
                    comment = column.get('comment', '无注释')
                    table_schema += f"  - {column['name']}: {str(column['type'])}-{pk_indicator} [注释：{comment}]\n"

                if foreign_keys:
                    table_schema += "外键约束:\n"
                    for fk in foreign_keys:
                        table_schema += f"  -{fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_table']}"

                if indexes:
                    table_schema += "索引信息: \n"
                    for idx in indexes:
                        if not idx['name'].startswith('sqlite_'):
                            table_schema += f"  - {idx['name']}:{idx['column_names']} ({'唯一' if idx['unique'] else '非唯一' })\n" # TODO

                schema_info.append(table_schema)

            return "\n".join(schema_info) if schema_info else "未找到匹配的表"
        except Exception as e:
            log.exception(e)
            raise ValueError(f"获取表模式失败：{str(e)}")

    def execute_query(self, query: str) -> str:
        """
        执行 SQL 查询并返回结果

        Args:
            query: SQL 查询语句

        Returns:
            SQL 执行的结果
        """
        forbidden_keywords = ["insert", "update", "delete", "drop", "alert", "create", "grant", "truncate"]

        query_lower = query.lower().strip()
        if not query_lower.startswith(("select", "with")) and any(keyword in query_lower for keyword in forbidden_keywords):
            return "目前只允许执行 SELECT 和 WITH 操作"

        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(query))

                # 获取列表
                columns = result.keys()

                # 获取数据（限制返回行数防止内存溢出）
                rows = result.fetchmany(size=100)

                if not rows:
                    return "查询结果为空"

                # 格式化结果
                result_data = []
                for row in rows:
                    row_dict = {}
                    for i, col in enumerate(columns):
                        # 处理无法序列号的数据类型
                        try:
                            # 尝试 JSON 序列化来检测是否可序列化
                            if row[i] is not None:
                                json.dumps(row[i])
                            row_dict[col] = row[i]
                        except (TypeError, ValueError):
                            row_dict[col] = str(row[i])

                    result_data.append(row_dict)

            return json.dumps(result_data, ensure_ascii=False, indent=2)
        except Exception as e:
            log.exception(e)
            raise e

    def validate_query(self, query: str) -> str:
        if not query or not query.strip():
            return "查询不能为空"

        # 检查是否已 SELECT 或 WITH 开头
        query_lower = query.lower().strip()
        if not query_lower.startswith(("select", "with")):
            return "警告，目前只能处理 SELECT 或 WITH 语句。"

        # 尝试解析查询，不实际执行
        try:
            with self.engine.connect() as conn:
                # parsed_query = text(query) # 使用 SQLAlchemy 的 text() 解析但不执行
                # compiled = parsed_query.compile(compile_kwargs={"literal_binds": True}) # 尝试编译检查语法

                if self.engine.dialect.name == "mysql":
                    explain_query = text(f"EXPLAIN {query}")
                else:
                    explain_query = text(f"EXPLAIN {query}") # 根据其它数据库语言进行修改，不一定是 EXPLAIN

                conn.execute(explain_query)
                return "SQL 语法正确"
        except Exception as e:
            log.exception(e)
            raise f"SQL 语法错误：{e}"


if __name__ == '__main__':
    mysql_util = MySqlUtil("mysql+pymysql://root:123456@192.168.1.29:3306/test_db?charset=utf8")
    print(mysql_util.get_table_names())
    print(mysql_util.get_tables_with_comments())
    print(mysql_util.get_table_schema(['sys_users']))