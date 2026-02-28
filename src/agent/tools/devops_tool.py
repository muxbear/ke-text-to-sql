from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field, create_model


class CreateGitLabProjectToolArgs(BaseModel):
    project_name: str = Field(..., description="Gitlab 项目名称")

class CreateGitLabProject(BaseTool):
    name: str = "CreateProject" # 工具名称
    description: str = "在 Gitlab 中创建一个项目" # 工具描述

    # 第一种写法
    # args_schema: Type[BaseModel] = CreateProjectToolArgs # 工具参数 schema

    # 第二中写法
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("CreateGitLabProjectToolArgs", project_name=(str, Field(..., description="Gitlab 项目名称")))

    def _run(self, project_name) -> bool:
        print(f'已经成功在 gitlab 中创建仓库 {project_name}')
        return True

    async def _run(self, project_name) -> bool:
        return self.run(project_name)
