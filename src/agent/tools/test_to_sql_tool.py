
from typing import Any, Optional, List

from langchain_core.tools import BaseTool
from pydantic import create_model, Field

from agent.utils.db_utils import MySQLDataBaseManage
from agent.utils.log_utils import log


class ListTableTool(BaseTool):
    """列出数据库中所有的表机器描述信息"""
    name: str = "sql_db_list_tables"
    description: str = "列出MYSQL数据库中的所有表名及其描述信息，当需要了解数据库中有哪些表及表的用途时，使用此工具获取"

    #数据库管理器实例
    db_manager:MySQLDataBaseManage

    def _run(self) -> str:
        try:
            tables_info = self.db_manager.get_tables_with_comments()
            result = f"数据库中共有{len(tables_info)}张表:\n\n"
            for i,table in enumerate(tables_info):
                table_name = table["table_name"]
                table_comment = table["table_comment"]
                if not table_comment or table_comment.isspace():
                    description_display = "(暂无描述)"
                else:
                    description_display = table_comment

                result +=f"{i+1}.表名:{table_name}\n"
                result +=f"    描述:{description_display}\n\n"
            return result
        except Exception as e:
            log.exception(e)
            return f"列出表时出错:{str(e)}"

class TablesSchemaTool(BaseTool):
    """获取表的模式信息"""
    name: str = "sql_db_schema"
    description: str = "获取数据库中指定表的详细模式信息，包含定义，主键，外键等，输入应为逗号分隔的表名列表，以获取所有的表信息"
    db_manager:MySQLDataBaseManage
    def __init__(self,**kwargs):
        super().__init__(**kwargs)

        self.args_schema = create_model("TableSchemaToolArgs",table_names=(Optional[str],Field(...,description="逗号分隔表名列表，如：id,name,num")))

    def _run(self,table_names: Optional[str]=None) -> str:
        """返回表的结构"""
        try:
            table_list = None
            if table_names:
                table_list = [name.strip() for name in table_names.split(",")]
            schema_info = self.db_manager.get_table_schema(table_list)
            return schema_info if schema_info else "未找到匹配的表"
        except Exception as e:
            log.exception(e)
            return f"获取表模式信息时出错:{str(e)}"
    async def _arun(self,table_names: Optional[str]=None) -> str:
        """异步执行"""
        return  self._run(table_names)

class SQLQueryTool(BaseTool):
    """执行SQL查询"""
    name: str = "sql_db_query"
    description: str = "在MYSQL数据库上执行安全的SELECT查询并返回结果，输入应该为有效的SELECT语句"
    db_manager:MySQLDataBaseManage
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("SQLQueryToolArgs",query=(str, Field(..., description="有效的SELECT语句")))
    def _run(self,query:str) -> str:
        try:
            result = self.db_manager.execute_query(query)
            return  result
        except Exception as e:
            log.exception(e)
            return f"执行查询时出错:{str(e)}"
    async def _arun(self,query:str) -> str:
        return self._run(query)

class SQLQueryCheckTool(BaseTool):
    """执行SQL查询"""
    name: str = "sql_db_query_checker"
    description: str = "检查SQL查询语句是否正确，提供验证反馈，输入应该为要检查的SELECT语句"
    db_manager:MySQLDataBaseManage
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("SQLQueryCheckToolArgs",query=(str, Field(..., description="需要进行检查的SQL语句")))
    def _run(self,query:str) -> str:
        try:
            result = self.db_manager.validate_query(query)
            return result
        except Exception as e:
            log.exception(e)
            return f"检查时出错:{str(e)}"
    async def _arun(self,query:str) -> str:
        return self._run(query)
if __name__ == '__main__':
    #数据库信息
    username = "root"
    password = "6205194max"
    host = "127.0.0.1"
    port = 3306
    database = "test"
    connection_string = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
    manager = MySQLDataBaseManage(connection_string)
    # tool = ListTableTool(db_manager=manager)
    # print(tool.invoke({}))
    # tool = TablesSchemaTool(db_manager=manager)
    # print(tool.invoke({"table_names":["customers","orders","products"]}))
    # tool = SQLQueryTool(db_manager=manager)
    # print(tool.invoke("select * from customers"))
    tool = SQLQueryCheckTool(db_manager=manager)
    print(tool.invoke({"query": "select count(*) from customers"}))