/**
 * Sidebar - 侧边栏模块
 * 负责：表列表渲染、搜索过滤、表选择
 */
class Sidebar {
    constructor() {
        this.listEl = document.getElementById('tableList');
        this.searchEl = document.getElementById('tableSearch');
        this.rawTables = [];
        this._bindEvents();
    }

    _bindEvents() {
        this.searchEl.addEventListener('input', () => {
            this._render(this.searchEl.value);
        });
    }

    /** 加载表列表 */
    async loadTables() {
        try {
            const tables = await ErrorHandler.wrap(apiClient.getTables(), '加载表列表');
            this.rawTables = tables || [];
            this._render();
        } catch (err) {
            console.error('加载表列表失败:', err);
        }
    }

    /** 渲染表列表 */
    _render(filter = '') {
        const filterLower = filter.toLowerCase();
        const filtered = this.rawTables.filter(t =>
            t.name.toLowerCase().includes(filterLower)
        );

        this.listEl.innerHTML = filtered.map(t => `
            <div class="table-item ${t.name === AppState.currentTable ? 'table-item--active' : ''}"
                 data-table="${t.name}">
                <span class="table-item__icon">📋</span>
                <span class="table-item__name">${this._escapeHtml(t.name)}</span>
                <span class="table-item__count">${(t.row_count || 0).toLocaleString()}</span>
            </div>
        `).join('');

        // 绑定点击事件
        this.listEl.querySelectorAll('.table-item').forEach(item => {
            item.addEventListener('click', () => {
                const tableName = item.dataset.table;
                this.selectTable(tableName);
            });
        });
    }

    /** 选择表 */
    async selectTable(tableName) {
        AppState.currentTable = tableName;

        // 更新侧边栏高亮
        this.listEl.querySelectorAll('.table-item').forEach(item => {
            item.classList.toggle('table-item--active', item.dataset.table === tableName);
        });

        // 切换到数据网格视图
        ViewManager.switch('grid');

        // 加载数据
        if (App.grid) {
            await App.grid.loadTable(tableName);
        }

        // 更新工具栏标题
        document.getElementById('gridTitle').textContent = tableName;
    }

    /** HTML 转义 */
    _escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
}
