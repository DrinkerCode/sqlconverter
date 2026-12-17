# SQLConvertER · SQL 脚本转 ER 图工具

> 读入 SQL 建表脚本，自动生成单实体 ER 图

## 简介
写论文画 ER 图时开源的小工具：读入 SQL 建表脚本，自动解析表结构与外键关系，用 Graphviz 生成单实体 ER 图。

## 功能与内容
- SQL 解析（表、字段、外键）
- ER 图自动生成并输出图片
- 示例 db_struct.sql 与输出样例 er_output / er_diagrams

## 技术栈
Python、Graphviz

## 目录结构
```text
sqlconverter/
├── er_diagrams/
├── er_output/
├── img/
├── module/
├── .gitignore
├── db_struct.sql
├── entry.py
├── README.md
```

## 运行说明
python entry.py（需安装 Graphviz）

## 备注
无。
本仓库由本地项目整理后上传：已剔除 node_modules、虚拟环境、构建产物、模型权重、数据库等大文件，敏感配置（.env、API Key、口令）已移除或脱敏。
