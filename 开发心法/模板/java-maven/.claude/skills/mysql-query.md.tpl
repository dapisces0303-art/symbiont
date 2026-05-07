---
name: mysql-query
description: 查询{{project_name}}的MySQL数据库
---

## 数据库连接信息
- Host: {{db_host}}
- Port: {{db_port}}
- Database: {{db_name}}
- User: {{db_user}}
- 密码：从项目配置文件获取（application-local.yml 或类似配置）

## 查询命令模板
```bash
mysql -h {{db_host}} -P {{db_port}} -u {{db_user}} -p'密码' {{db_name}} -e "SQL语句"
```

## 注意事项
- 大表查询加 LIMIT
- 查看表结构：`SHOW CREATE TABLE 表名`
- 查看所有表：`SHOW TABLES`
