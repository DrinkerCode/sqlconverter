# file: main.py
import os
from module.plot_entity import generate_er_diagram, parse_sql_file

if __name__ == '__main__':
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SQL_PATH = os.path.join(BASE_DIR, 'db_struct.sql')
    OUTPUT_DIR = os.path.join(BASE_DIR, 'er_output')

    # 执行解析
    tables = parse_sql_file(SQL_PATH)

    # 调试输出
    print("\n[解析统计]")
    print(f"发现表数量: {len(tables)}")
    for name, data in tables.items():
        print(f"  {name}: {len(data['columns'])}字段, {len(data['relations'])}关联")

    # 生成图表
    generate_er_diagram(tables, OUTPUT_DIR)