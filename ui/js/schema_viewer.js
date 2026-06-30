/**
 * SchemaViewer - 表结构查看器
 * 负责：展示列定义、主键、外键、索引、建表 SQL
 */
class SchemaViewer {
    constructor() {
        this.tableName = null;
        this.schema = null;
        this._bindEvents();
    }

    _bindEvents() {
        document.getElementById('backToGridBtn').addEventListener('click', () => {
            if (this.tableName && App.grid) {
                ViewManager.switch('grid');
            }
        });
    }

    /** 加载并渲染 Schema */
    async load(tableName) {
        this.tableName = tableName;
        Loading.show();
        try {
            this.schema = await ErrorHandler.wrap(
                apiClient.getTableSchema(tableName),
                '加载表结构'
            );
            this._render();
            document.getElementById('schemaTitle').textContent =
                `表结构: ${tableName}`;
        } catch (err) {
            Toast.error(`加载表结构失败: ${err.message}`);
        } finally {
            Loading.hide();
        }
    }

    /** 渲染 Schema 内容 */
    _render() {
        const container = document.getElementById('schemaContent');
        if (!this.schema) {
            container.innerHTML = '<p>无法加载表结构</p>';
            return;
        }

        let html = '';

        // --- 基本信息 ---
        html += `
            <div class="schema-section">
                <h3 class="schema-section__title">基本信息</h3>
                <table class="schema-table">
                    <tr><th>属性</th><th>值</th></tr>
                    <tr><td>表名</td><td>${this._esc(this.schema.name)}</td></tr>
                    <tr><td>行数</td><td>${(this.schema.row_count || 0).toLocaleString()}</td></tr>
                    <tr><td>列数</td><td>${(this.schema.columns || []).length}</td></tr>
                    <tr><td>主键</td><td>${this.schema.primary_keys?.join(', ') || '无'}</td></tr>
                    <tr><td>索引数</td><td>${(this.schema.indexes || []).length}</td></tr>
                </table>
            </div>
        `;

        // --- 列定义 ---
        if (this.schema.columns && this.schema.columns.length > 0) {
            html += `
                <div class="schema-section">
                    <h3 class="schema-section__title">列定义</h3>
                    <table class="schema-table">
                        <thead>
                            <tr>
                                <th>列名</th>
                                <th>类型</th>
                                <th>主键</th>
                                <th>非空</th>
                                <th>默认值</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${this.schema.columns.map(col => `
                                <tr>
                                    <td><strong>${this._esc(col.name)}</strong></td>
                                    <td><code>${this._esc(col.type || 'ANY')}</code></td>
                                    <td>${col.pk ? '<span class="badge badge--primary">PK</span>' : '-'}</td>
                                    <td>${col.notnull ? '<span class="badge badge--warning">NOT NULL</span>' : '-'}</td>
                                    <td>${col.dflt_value !== undefined && col.dflt_value !== null
                                        ? this._esc(String(col.dflt_value)) : '-'}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }

        // --- 外键 ---
        if (this.schema.foreign_keys && this.schema.foreign_keys.length > 0) {
            html += `
                <div class="schema-section">
                    <h3 class="schema-section__title">外键约束</h3>
                    <table class="schema-table">
                        <thead>
                            <tr><th>列</th><th>引用表</th><th>引用列</th></tr>
                        </thead>
                        <tbody>
                            ${this.schema.foreign_keys.map(fk => `
                                <tr>
                                    <td>${this._esc(fk.from)}</td>
                                    <td>${this._esc(fk.table)}</td>
                                    <td>${this._esc(fk.to)}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }

        // --- 索引 ---
        if (this.schema.indexes && this.schema.indexes.length > 0) {
            html += `
                <div class="schema-section">
                    <h3 class="schema-section__title">索引</h3>
                    <table class="schema-table">
                        <thead>
                            <tr><th>索引名</th><th>定义</th></tr>
                        </thead>
                        <tbody>
                            ${this.schema.indexes.map(idx => `
                                <tr>
                                    <td>${this._esc(idx.name)}</td>
                                    <td><code>${this._esc(idx.sql || 'auto')
                                        .replace(/</g, '&lt;').replace(/>/g, '&gt;')}</code></td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }

        // --- 建表 SQL ---
        if (this.schema.create_sql) {
            html += `
                <div class="schema-section">
                    <h3 class="schema-section__title">建表 SQL</h3>
                    <div class="schema-sql">${this._esc(this.schema.create_sql)
                        .replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
                </div>
            `;
        }

        container.innerHTML = html;
    }

    /** 转义 HTML */
    _esc(str) {
        if (str === null || str === undefined) return '';
        const div = document.createElement('div');
        div.textContent = String(str);
        return div.innerHTML;
    }
}
