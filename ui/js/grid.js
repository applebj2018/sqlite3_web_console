/**
 * DataGrid - 数据网格模块
 * 负责：数据展示、分页、排序、搜索、CRUD 操作
 */
class DataGrid {
    constructor() {
        this.tableName = null;
        this.page = 1;
        this.pageSize = 25;
        this.sortBy = null;
        this.sortOrder = 'asc';
        this.search = '';
        this.columns = [];
        this.total = 0;
        this.totalPages = 1;
        this.schema = null;

        this._bindEvents();
    }

    _bindEvents() {
        // 分页
        document.getElementById('prevPageBtn').addEventListener('click', () => {
            if (this.page > 1) {
                this.page--;
                this.loadData();
            }
        });
        document.getElementById('nextPageBtn').addEventListener('click', () => {
            if (this.page < this.totalPages) {
                this.page++;
                this.loadData();
            }
        });

        // 每页行数
        document.getElementById('pageSizeSelect').addEventListener('change', (e) => {
            this.pageSize = parseInt(e.target.value);
            this.page = 1;
            this.loadData();
        });

        // 搜索
        let searchTimer = null;
        document.getElementById('rowSearch').addEventListener('input', (e) => {
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => {
                this.search = e.target.value;
                this.page = 1;
                this.loadData();
            }, 300);
        });

        // 新增行
        document.getElementById('addRowBtn').addEventListener('click', () => {
            this._openInsertModal();
        });

        // 导出
        document.getElementById('exportBtn').addEventListener('click', () => {
            this._exportData();
        });
    }

    /** 加载表数据 */
    async loadTable(tableName) {
        this.tableName = tableName;
        this.page = 1;
        this.search = '';
        this.sortBy = null;
        this.sortOrder = 'asc';
        document.getElementById('rowSearch').value = '';

        // 加载 schema 用于 CRUD 操作
        try {
            this.schema = await apiClient.getTableSchema(tableName);
        } catch (err) {
            console.error('加载 schema 失败:', err);
        }

        await this.loadData();
    }

    /** 加载数据 */
    async loadData() {
        Loading.show();
        try {
            const result = await ErrorHandler.wrap(
                apiClient.getRows(this.tableName, {
                    page: this.page,
                    page_size: this.pageSize,
                    sort_by: this.sortBy,
                    sort_order: this.sortOrder,
                    search: this.search || undefined
                }),
                '加载数据'
            );

            if (result.success) {
                this.columns = result.rows.length > 0 ? Object.keys(result.rows[0]) : [];
                this.total = result.total;
                this.totalPages = result.total_pages;
                this._renderTable(result.rows);
                this._renderPagination();
                document.getElementById('gridCount').textContent =
                    `共 ${this.total.toLocaleString()} 行`;
            }
        } catch (err) {
            console.error('加载数据失败:', err);
        } finally {
            Loading.hide();
        }
    }

    /** 渲染数据表格 */
    _renderTable(rows) {
        const thead = document.getElementById('tableHead');
        const tbody = document.getElementById('tableBody');

        // 表头
        thead.innerHTML = `
            <tr>
                ${this.columns.map(col => `
                    <th class="${this.sortBy === col ? 'sorted' : ''}"
                        data-column="${col}">
                        ${this._escapeHtml(col)}
                        <span class="sort-icon">${this._getSortIcon(col)}</span>
                    </th>
                `).join('')}
            </tr>
        `;

        // 表头点击排序
        thead.querySelectorAll('th').forEach(th => {
            th.addEventListener('click', () => {
                const col = th.dataset.column;
                if (this.sortBy === col) {
                    this.sortOrder = this.sortOrder === 'asc' ? 'desc' : 'asc';
                } else {
                    this.sortBy = col;
                    this.sortOrder = 'asc';
                }
                this.page = 1;
                this.loadData();
            });
        });

        // 表体
        tbody.innerHTML = rows.map(row => `
            <tr>
                ${this.columns.map(col => {
                    const val = row[col];
                    if (val === null || val === undefined) {
                        return `<td class="cell-null">NULL</td>`;
                    }
                    if (typeof val === 'string' && val.length > 80) {
                        return `<td title="${this._escapeHtml(val)}">${this._escapeHtml(val.substring(0, 80))}...</td>`;
                    }
                    return `<td>${this._escapeHtml(String(val))}</td>`;
                }).join('')}
            </tr>
        `).join('');

        // 点击行编辑
        tbody.querySelectorAll('tr').forEach((tr, idx) => {
            tr.style.cursor = 'pointer';
            tr.addEventListener('click', () => {
                this._openEditModal(rows[idx]);
            });
        });
    }

    /** 渲染分页 */
    _renderPagination() {
        document.getElementById('pageInfo').textContent =
            `第 ${this.page} / ${this.totalPages} 页`;
        document.getElementById('prevPageBtn').disabled = this.page <= 1;
        document.getElementById('nextPageBtn').disabled = this.page >= this.totalPages;
    }

    /** 排序图标 */
    _getSortIcon(col) {
        if (this.sortBy !== col) return '⇅';
        return this.sortOrder === 'asc' ? '↑' : '↓';
    }

    /** HTML 转义 */
    _escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    /** 打开插入模态框 */
    _openInsertModal() {
        if (!this.schema || !this.schema.columns) {
            Toast.error('无法获取表结构');
            return;
        }

        const formHTML = this._buildFormHTML({}, false);
        Modal.open(`新增行 - ${this.tableName}`, formHTML, async () => {
            const data = this._collectFormData();
            try {
                await apiClient.insertRow(this.tableName, data);
                Toast.success('插入成功');
                this.loadData();
                // 刷新侧边栏计数
                await App.sidebar.loadTables();
            } catch (err) {
                Toast.error(`插入失败: ${err.message}`);
            }
        });
    }

    /** 打开编辑模态框 */
    _openEditModal(row) {
        if (!this.schema || !this.schema.columns) {
            Toast.error('无法获取表结构');
            return;
        }

        const pkCol = this.schema.primary_keys?.[0] || this.columns[0];
        const pkValue = row[pkCol];
        const formHTML = this._buildFormHTML(row, true, pkCol);
        Modal.open(`编辑行 - ${this.tableName} (ID: ${pkValue})`, formHTML, async () => {
            const data = this._collectFormData(true);
            try {
                await apiClient.updateRow(this.tableName, pkValue, data);
                Toast.success('更新成功');
                this.loadData();
            } catch (err) {
                Toast.error(`更新失败: ${err.message}`);
            }
        });

        // 添加删除按钮
        const footer = document.querySelector('.modal__footer');
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'btn btn--danger';
        deleteBtn.textContent = '删除';
        deleteBtn.style.marginRight = 'auto';
        deleteBtn.addEventListener('click', async () => {
            if (confirm(`确定要删除 ID=${pkValue} 的记录吗？`)) {
                try {
                    await apiClient.deleteRow(this.tableName, pkValue);
                    Toast.success('删除成功');
                    Modal.close();
                    this.loadData();
                    await App.sidebar.loadTables();
                } catch (err) {
                    Toast.error(`删除失败: ${err.message}`);
                }
            }
        });
        footer.insertBefore(deleteBtn, footer.firstChild);
        // 清理：关闭时移除删除按钮
        const origClose = Modal.close.bind(Modal);
        Modal.close = () => {
            if (deleteBtn.parentNode) deleteBtn.remove();
            origClose();
            Modal.close = origClose;
        };
    }

    /** 构建表单 HTML */
    _buildFormHTML(row, isEdit, excludeCol) {
        const cols = this.schema.columns.filter(c => {
            if (isEdit && c.name === excludeCol) return false;
            if (c.pk && !isEdit) return false; // 非编辑时跳过主键
            return true;
        });

        return cols.map(col => {
            const val = row[col.name] || '';
            const type = col.type || 'TEXT';
            const inputType = this._mapTypeToInput(type);
            const required = col.notnull ? 'required' : '';
            return `
                <div class="form-group">
                    <label>${this._escapeHtml(col.name)} <span style="color:var(--color-text-tertiary)">(${col.type})</span></label>
                    <input type="${inputType}" class="input" name="${col.name}"
                           value="${this._escapeHtml(String(val))}" ${required}>
                    <div class="form-hint">${col.dflt_value ? '默认: ' + col.dflt_value : (col.notnull ? '必填' : '可选')}</div>
                </div>
            `;
        }).join('');
    }

    /** 收集表单数据 */
    _collectFormData(skipFirst = false) {
        const data = {};
        const inputs = document.querySelectorAll('#modalBody input[name]');
        inputs.forEach((input, i) => {
            if (skipFirst && i === 0) return;
            const name = input.name;
            let val = input.value;
            // 尝试类型转换
            if (val === '' || val === 'null' || val === 'NULL') {
                val = null;
            } else if (!isNaN(val) && val !== '' && input.type === 'number') {
                val = parseFloat(val);
            }
            data[name] = val;
        });
        return data;
    }

    /** SQL 类型映射到 HTML input 类型 */
    _mapTypeToInput(sqlType) {
        const t = sqlType.toUpperCase();
        if (t.includes('INT')) return 'number';
        if (t.includes('REAL') || t.includes('FLOA') || t.includes('DOUB')) return 'number';
        if (t.includes('BLOB')) return 'text';
        return 'text';
    }

    /** 导出数据 */
    async _exportData() {
        try {
            const result = await apiClient.exportTable(this.tableName, 'csv');
            if (result.ok && result.blob) {
                const url = URL.createObjectURL(result.blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `${this.tableName}.csv`;
                a.click();
                URL.revokeObjectURL(url);
                Toast.success('导出成功');
            }
        } catch (err) {
            Toast.error(`导出失败: ${err.message}`);
        }
    }
}
