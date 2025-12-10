import json
from typing import Optional, List
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
from agent.utils.log_utils import log


class MySQLDataBaseManage:
    """mysql数据库管理器,负责数据库链接和基本操作"""
    def __init__(self,connection_string: str):
        """
        初始化数据库链接

        Args:
            connection_string:mysql连接字符串,格式为
            mysql+pymysql://user:password@host:port/dbname
        """
        self.engine = create_engine(connection_string,pool_size = 5, pool_recycle = 1800)
    def get_tables_name(self) -> list[str]:
        """获取所有表名"""
        try:
            #创建Inspector对象
            inspector = inspect(self.engine)
            return inspector.get_table_names()
        except Exception as e:
            log.exception(e)
            raise ValueError(f"获取表名失败{str(e)}")

    def get_tables_with_comments(self) -> list[dict]:
        """
        获取数据库中所有表的名称和描述信息
        Returns:
          List[dict] : 一个字符串，每个字典包含 'table_name' 和 ‘table_comment’键
        """
        try:
            # 构建查询语句,从 INFORMATION_SCHEMA.TABLES 中获取表名和注释
            query = text("""SELECT table_name,table_comment 
            FROM information_schema.tables 
            WHERE table_schema = DATABASE() 
            AND table_type = 'BASE TABLE' 
            ORDER BY table_name""")
            with self.engine.connect() as conn:
                result = conn.execute(query)
                #将结果转换为字典列表，便于后续处理
                table_info = [{'table_name':row[0],'table_comment':row[1]} for row in result]
                return table_info
        except Exception as e:
            log.exception(e)
            raise ValueError(f"获取表名及描述信息失败{str(e)}")

    def get_table_schema(self,table_name: Optional[List[str]] = None) -> str:
        """
        获取指定表模式信息（包含字段注释）
        :param table_name: 表名列表，如果为None则获取所有表
        """
        try:
            inspector = inspect(self.engine)
            schema_info = []
            table_to_process = table_name if table_name else inspector.get_table_names()
            for table_name in table_to_process:
                #获取表的结构信息
                columns = inspector.get_columns(table_name)
                pk_constraint = inspector.get_pk_constraint(table_name)
                primary_keys = pk_constraint['constrained_columns'] if pk_constraint else []
                foreign_keys = inspector.get_foreign_keys(table_name)
                indexes = inspector.get_indexes(table_name)

                #构建表模式描述
                table_schema = f"表名:{table_name}\n"
                table_schema += "列信息:\n"
                for column in columns:
                    #检查该列是否在主键列表中
                    pk_indicator = "(主键)" if column['name'] in primary_keys else ""
                    #获取字段注释，如果不存在则显示"无注释"
                    comment = column.get('comment','无注释')
                    table_schema +=f"  - {column['name']}:{str(column['type'])}{pk_indicator} [注释:{comment}]\n"
                if foreign_keys:
                    table_schema += "外键约束:\n"
                    for fk in foreign_keys:
                        table_schema += f"  - {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_schema']}\n"
                if indexes:
                    table_schema += "索引信息:\n"
                    for index in indexes:
                        if not index['name'].startswith('sqlite_'):
                            table_schema += (
                                f"  - {index['name']}: {index['column_names']} "
                                f"({'唯一' if index['unique'] else '非唯一'})\n"
                            )
                schema_info.append(table_schema)
            return "\n".join(schema_info) if schema_info else "未找到匹配的表"
        except Exception as e:
            log.exception(e)
            raise ValueError(f"获取表模式失败{str(e)}")

    def execute_query(self,query: str) -> str:
        """
        执行SQL查询并返回结果
        :param query: SQL查询语句
        :return:
        """
        #安全检查: 防止数据修改操作
        forbidden_keywords = ['insert', 'update', 'delete','drop','alter','create','grant','truncate']
        query_lower = query.lower().strip()
        #检查是否以SELECT开头(允许子查询等复杂情况)
        if not query_lower.startswith(('select','with')) and any(
            keyword in query_lower for keyword in forbidden_keywords):
            raise ValueError("出于安全考虑只允许执行SELECT查询和WITH查询")
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(query))
                #获取列名
                columns = result.keys()

                #获取数据(限制返回行数，防止内存溢出)
                rows = result.fetchmany(100)

                if not rows:
                    return "查询结果为空"
                #格式化结果
                result_data = []
                for row in rows:
                    row_dict = {}
                    for i,col in enumerate(columns):
                        #处理无法序列化的数据类型
                        try:
                            #尝试Json序列化
                            if row[i] is not None:
                                json.dumps(row[i])
                                row_dict[col] = row[i]
                        except Exception as e:
                            row_dict[col] = str(row[i])
                    result_data.append(row_dict)
                return  json.dumps(result_data,ensure_ascii=False,indent=2)
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"SQL执行错误：{str(e)}")

    def validate_query(self,query: str) -> str:
        """
        检查SQL语句的语法是否正确
        :param query: 要检查的SQL语句
        :return:
        """
        #基本的语法检查
        if not query or not query.strip():
            return "错误：查询不能为空"
        #检查是否以SELECT或WITH开头
        query_lower = query.lower().strip()
        if not query_lower.startswith(('select','with')):
            return "警告： 建议使用SELECT或WITH查询，其他语句可能会被限制"
        #尝试解析查询
        try:
            with self.engine.connect() as conn:
                #使用SQLAlchemy的text()来解析但不执行
                # parsed_query = text(query)
                # #尝试编译查询来检查语法(只能检查一部分错误)
                # compiled = parsed_query.compile(compile_kwargs={"literal_binds": True})
                #使用MYSQL EXPLAIN来检查语法错误，其他数据库参考官方文档
                if self.engine.dialect.name == 'mysql':
                    explain_query = text(f"EXPLAIN {query}")
                else:
                    #对于其他数据库(如SQLite)，它们语法相似
                    explain_query = text(f"EXPLAIN {query}")
                conn.execute(explain_query)
                return "SQL查询语法正确,已通过数据库EXPLAIN验证"
        except Exception as e:
            log.exception(e)
            return f"SQL语法错误:{str(e)}"

if __name__ == '__main__':
    #数据库信息
    username = "root"
    password = "6205194max"
    host = "127.0.0.1"
    port = 3306
    database = "test"
    connection_string = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
    manage = MySQLDataBaseManage(connection_string)
    print(manage.get_table_schema(["customers","orders"]))