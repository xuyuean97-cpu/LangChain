#获得当前项目的绝对路径
import os.path
import sys

from loguru import logger

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_dir = os.path.join(root_dir, "logs") #存放项目日志目录的绝对路径

if not os.path.exists(log_dir):
    os.makedirs(log_dir)

#LOG_FILE = "translation.log" #存储日志的文件
#Trace < Debug < Info < Success < Warning < Error < Critical

class MyLogger:
    def __init__(self):
        #log_file_path = os.path.join(log_dir, Log_FILE)
        self.logger = logger
        self.logger.remove()
        # 添加控制台输出格式,sys.stdout为输出到屏幕
        self.logger.add(sys.stdout,level="DEBUG",
                        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                               "{process.name} | " #进程名
                               "{thread.name} | "  #线程名
                               "<cyan>{module}</cyan>.<cyan>{function}</cyan>" # 模块名.模块方法
                               ":<cyan>{line}</cyan> | " #行号
                               "<level>{level}</level>:" #等级
                               "<level>{message}</level>",) #日志内容
        # self.logger.add(log_file_path,level="DEBUG", encoding='UTF-8',
        #                 format='{time:YYYYMMDD HH:mm:ss} - '  #时间
        #                         "{process.name} | " #进程名
        #                        "{thread.name} | " #线程名
        #                        '{module}.{function}:{line} - {level} -{message}',#模块名.模块方法
        #                 rotation="10MB",
        #                 retention=20 )


    def get_logger(self):
        return self.logger


log = MyLogger().get_logger()

if __name__ == '__main__':
    log.success("success")


