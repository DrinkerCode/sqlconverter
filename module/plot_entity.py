# file: module/plot_entity.py
import os
import re
import graphviz


def parse_sql_file(file_path):
    """增强版解析器，支持隐式外键检测"""
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        content = re.sub(r'--.*', '', f.read())  # 移除行注释

    # 表结构解析
    table_pattern = re.compile(
        r"CREATE TABLE `(\w+)`\s*$(.*?)$\s*ENGINE\s*=\s*\w+",
        re.IGNORECASE | re.DOTALL
    )

    # 字段解析正则（增强版）
    column_pattern = re.compile(
        r"`(\w+)`\s+([\w$$]+)\s*(?:COLLATE\s+[\w_]+)?.*?(?:COMMENT\s+'((?:''|[^'])*)')?",
        re.IGNORECASE
    )

    tables = {}
    column_index = {}  # 用于隐式关联检测

    # 第一阶段：基础解析
    for table_match in table_pattern.finditer(content):
        table_name = table_match.group(1)
        columns = []
        pk_columns = set()

        # 解析主键
        pk_match = re.search(r"PRIMARY KEY $`([^)]+)`$", table_match.group(2))
        if pk_match:
            pk_columns.update(pk_match.group(1).split('`,`'))

        # 解析字段
        for col_match in column_pattern.finditer(table_match.group(2)):
            col_name = col_match.group(1)
            col_type = col_match.group(2).upper()
            col_comment = col_match.group(3) or col_name

            columns.append({
                "name": col_name,
                "type": col_type,
                "comment": col_comment,
                "is_pk": col_name in pk_columns
            })

            # 建立字段索引
            column_index.setdefault(col_name, []).append(table_name)

        tables[table_name] = {
            "columns": columns,
            "relations": []
        }

    # 第二阶段：隐式关联检测
    implicit_rules = [
        (r'_id$', lambda c: c[:-3]),  # user_id → user
        (r'bianhao$', lambda c: c),  # zichanbianhao → zichanxinxi
        (r'^(\w+)ming$', lambda c: c[:-4])  # shebeimingcheng → shebei
    ]

    for table_name, data in tables.items():
        for col in data['columns']:
            # 基于命名规则的隐式关联
            for pattern, transform in implicit_rules:
                if re.search(pattern, col['name']):
                    ref_table_candidate = transform(col['name'])
                    if ref_table_candidate in tables:
                        # 查找目标表的主键
                        target_pk = next(
                            (c['name'] for c in tables[ref_table_candidate]['columns'] if c['is_pk']),
                            None
                        )
                        if target_pk:
                            data['relations'].append({
                                'source': col['name'],
                                'target_table': ref_table_candidate,
                                'target_column': target_pk,
                                'implicit': True
                            })

            # 基于字段类型匹配（如关联表名_id）
            if col['type'].startswith('VARCHAR') and '_id' in col['name']:
                ref_table = col['name'].rsplit('_', 1)[0]
                if ref_table in tables:
                    data['relations'].append({
                        'source': col['name'],
                        'target_table': ref_table,
                        'target_column': 'id',
                        'implicit': True
                    })

    return tables


def generate_er_diagram(tables, output_dir, use_chinese=True):
    """生成高兼容性ER图"""
    dot = graphviz.Digraph(
        'ERD',
        filename=os.path.join(output_dir, 'er_diagram'),
        format='png',
        engine='dot',
        graph_attr={
            'rankdir': 'TB',
            'fontname': 'Microsoft YaHei',
            'nodesep': '0.4',
            'ranksep': '0.8'
        },
        node_attr={
            'shape': 'plaintext',
            'fontname': 'SimSun'
        }
    )

    # 生成表节点
    for table_name, data in tables.items():
        label = [
            f'''<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0">
            <TR><TD COLSPAN="2" BGCOLOR="#e7e7e7" ALIGN="CENTER">{table_name}</TD></TR>'''
        ]

        for col in data['columns']:
            port = f"{table_name}_{col['name']}"
            style = 'BORDER="0"' if col['is_pk'] else ''
            label.append(
                f'<TR><TD PORT="{port}" {style}>{col["comment"] if use_chinese else col["name"]}</TD>'
                f'<TD {style}>{col["type"]}</TD></TR>'
            )
        label.append('</TABLE>>')

        dot.node(table_name, ''.join(label))

    # 生成关系连线
    for table_name, data in tables.items():
        for rel in data['relations']:
            src_port = f"{table_name}_{rel['source']}"
            tgt_port = f"{rel['target_table']}_{rel['target_column']}"

            dot.edge(
                f"{table_name}:{src_port}",
                f"{rel['target_table']}:{tgt_port}",
                arrowhead='crow',
                style='dashed' if rel.get('implicit') else 'solid',
                color='#ff6666' if rel.get('implicit') else '#0066cc',
                label=' (隐式)' if (use_chinese and rel.get('implicit')) else ''
            )

    # 生成输出
    os.makedirs(output_dir, exist_ok=True)
    output_path = dot.render()
    print(f"ER图已生成到：{os.path.abspath(output_path)}")


