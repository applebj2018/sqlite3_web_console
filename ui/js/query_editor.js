/**
 * QueryEditor - SQL 查询编辑器
 * 负责：SQL 输入、执行、结果展示、分页
 */
class QueryEditor {
    constructor() {
        this.sql = '';
        this.page = 1;
        this.pageSize = 25;
        this.total = 0;
        this.totalPages = 1;
        this.columns = [];
        this._bindEvents();
    }

    _bindEvents() {
        document.getElementById('executeQueryBtn').addEventListener('click', () => {
            this.execute();
        });

        // Ctrl+Enter 快捷执行
        document.getElementById('sqlEditor').addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                this.execute();
            }
        });

        document.getElementById('queryPrevBtn').addEventListener('click', () => {
            if (this.page > 1) {
                this.page--;
                this.execute();
            }
        });

        document.getElementById('queryNextBtn').addEventListener('click', () => {
            if (this.page < this.totalPages) {
                this.page++;
                this.execute();
            }
        });
    }

    /** 执行 SQL 查询 */
    async execute() {
        const editor = document.getElementById('sqlEditor');
        const sql = editor.value.trim();

        if (!sql) {
            Toast.warning('请输入 SQL 查询语句');
            return;
        }

        this.sql = sql;
        this.page = 1;
        Loading.show();

        try {
            const result = await ErrorHandler.wrap(
                apiClient.executeQuery(sql, this.page, this.pageSize),
                '执行 SQL 查询'
            );

            if (result.success) {
                this.columns = result.columns || (result.rows.length > 0 ? Object.keys(result.rows[0]) : []);
                this.total = result.total || result.rows.length;
                this.totalPages = result.total_pages || 1;
                this._renderResult(result.rows);
                this._renderPagination();
                document.getElementById('queryInfo').textContent =
                    `共 ${this.total.toLocaleString()} 行结果`;

                // 显示分页控件
                if (this.totalPages > 1) {
                    document.getElementById('queryPagination').style.display = 'flex';
                } else {
                    document.getElementById('queryPagination').style.display = 'none';
                }
            } else {
                document.getElementById('queryInfo').textContent =
                    `错误: ${result.error || '查询失败'}`;
                this._clearTable();
            }
        } catch (err) {
            document.getElementById('queryInfo').textContent =
                `错误: ${err.message}`;
            this._clearTable();
        } finally {
            Loading.hide();
        }
    }

    /** 渲染查询结果 */
    _renderResult(rows) {
        const thead = document.getElementById('queryTableHead');
        const tbody = document.getElementById('queryTableBody');

        if (!rows || rows.length === 0) {
            thead.innerHTML = '';
            tbody.innerHTML = '<tr><td style="text-align:center;padding:2rem;color:var(--color-text-tertiary)">无数据</td></tr>';
            return;
        }

        // 表头
        thead.innerHTML = `
            <tr>
                ${this.columns.map(col => `
                    <th>${this._esc(col)}</th>
                `).join('')}
            </tr>
        `;

        // 表体
        tbody.innerHTML = rows.map(row => `
            <tr>
                ${this.columns.map(col => {
                    const val = row[col];
                    if (val === null || val === undefined) {
                        return '<td class="cell-null">NULL</td>';
                    }
                    const str = String(val);
                    if (str.length > 100) {
                        return `<td title="${this._esc(str)}">${this._esc(str.substring(0, 100))}...</td>`;
                    }
                    return `<td>${this._esc(str)}</td>`;
                }).join('')}
            </tr>
        `).join('');
    }

    /** 渲染分页 */
    _renderPagination() {
        document.getElementById('queryPageInfo').textContent =
            `第 ${this.page} / ${this.totalPages} 页`;
        document.getElementById('queryPrevBtn').disabled = this.page <= 1;
        document.getElementById('queryNextBtn').disabled = this.page >= this.totalPages;
    }

    /** 清空表格 */
    _clearTable() {
        document.getElementById('queryTableHead').innerHTML = '';
        document.getElementById('queryTableBody').innerHTML =
            '<tr><td style="text-align:center;padding:2rem;color:var(--color-danger)">查询出错</td></tr>';
        document.getElementById('queryPagination').style.display = 'none';
    }

    /** 转义 HTML */
    _esc(str) {
        if (str === null || str === undefined) return '';
        const div = document.createElement('div');
        div.textContent = String(str);
        return div.innerHTML;
    }
}
