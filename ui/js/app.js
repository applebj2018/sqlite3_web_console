/**
 * App - 应用主逻辑
 * 负责：初始化、主题管理、视图切换、全局事件、Toast 通知
 */

// ========== 全局状态 ==========
const AppState = {
    currentTable: null,
    currentView: 'welcome',
    dbInfo: null,
    tables: [],
    theme: localStorage.getItem('theme') || 'light'
};

// ========== Toast 通知系统 ==========
const Toast = {
    container: null,

    init() {
        this.container = document.getElementById('toastContainer');
    },

    show(message, type = 'info', duration = 3000) {
        if (!this.container) this.init();
        const toast = document.createElement('div');
        toast.className = `toast toast--${type}`;
        toast.textContent = message;
        this.container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(20px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },

    success(msg) { this.show(msg, 'success'); },
    error(msg) { this.show(msg, 'error'); },
    info(msg) { this.show(msg, 'info'); }
};

// ========== 加载指示器 ==========
const Loading = {
    show() {
        document.getElementById('loadingOverlay').classList.remove('view--hidden');
    },
    hide() {
        document.getElementById('loadingOverlay').classList.add('view--hidden');
    }
};

// ========== 主题管理 ==========
const ThemeManager = {
    init() {
        this.apply(AppState.theme);
        document.getElementById('themeToggle').addEventListener('click', () => {
            this.toggle();
        });
    },

    toggle() {
        AppState.theme = AppState.theme === 'light' ? 'dark' : 'light';
        localStorage.setItem('theme', AppState.theme);
        this.apply(AppState.theme);
    },

    apply(theme) {
        document.documentElement.setAttribute('data-theme', theme);
    }
};

// ========== 视图切换 ==========
const ViewManager = {
    views: ['welcome', 'grid', 'schema', 'query'],

    init() {
        // 底部导航按钮
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                const view = tab.dataset.view;
                this.switch(view);
            });
        });
    },

    switch(viewName) {
        // 隐藏所有视图
        this.views.forEach(v => {
            const el = document.getElementById(`${v}View`);
            if (el) el.classList.add('view--hidden');
        });

        // 显示目标视图
        const target = document.getElementById(`${viewName}View`);
        if (target) target.classList.remove('view--hidden');

        // 更新导航按钮状态
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.toggle('nav-tab--active', tab.dataset.view === viewName);
        });

        AppState.currentView = viewName;
    }
};

// ========== 模态框 ==========
const Modal = {
    overlay: null,
    title: null,
    body: null,
    onConfirm: null,

    init() {
        this.overlay = document.getElementById('modalOverlay');
        this.title = document.getElementById('modalTitle');
        this.body = document.getElementById('modalBody');

        document.getElementById('modalCloseBtn').addEventListener('click', () => this.close());
        document.getElementById('modalCancelBtn').addEventListener('click', () => this.close());
        document.getElementById('modalConfirmBtn').addEventListener('click', () => this.confirm());
        document.getElementById('modalDeleteBtn').addEventListener('click', () => this.deleteConfirm());
    },

    open(title, bodyHTML, onConfirm, onDelete) {
        this.title.textContent = title;
        this.body.innerHTML = bodyHTML;
        this.onConfirm = onConfirm;
        this.onDelete = onDelete;

        // 显示/隐藏删除按钮
        const deleteBtn = document.getElementById('modalDeleteBtn');
        if (deleteBtn) {
            deleteBtn.style.display = onDelete ? '' : 'none';
        }
        this.overlay.classList.remove('view--hidden');
    },

    close() {
        this.overlay.classList.add('view--hidden');
        this.onConfirm = null;
        this.onDelete = null;
    },

    confirm() {
        if (this.onConfirm) this.onConfirm();
        this.close();
    },

    async deleteConfirm() {
        if (this.onDelete) {
            const shouldClose = await this.onDelete();
            if (shouldClose) this.close();
        }
    }
};

// ========== 全局错误处理 ==========
const ErrorHandler = {
    async wrap(promise, context = '操作') {
        try {
            return await promise;
        } catch (err) {
            Toast.error(`${context}失败: ${err.message}`);
            throw err;
        }
    }
};

// ========== 应用初始化 ==========
const App = {
    sidebar: null,
    grid: null,
    schemaViewer: null,
    queryEditor: null,

    async init() {
        console.log('SQLite Web Console 初始化...');

        // 初始化子系统
        ThemeManager.init();
        Toast.init();
        ViewManager.init();
        Modal.init();

        // 初始化各模块
        this.sidebar = new Sidebar();
        this.grid = new DataGrid();
        this.schemaViewer = new SchemaViewer();
        this.queryEditor = new QueryEditor();

        // 加载数据库信息
        await this.loadDatabaseInfo();

        // 刷新按钮
        document.getElementById('refreshBtn').addEventListener('click', () => {
            this.loadDatabaseInfo();
        });

        console.log('初始化完成');
    },

    async loadDatabaseInfo() {
        Loading.show();
        try {
            const info = await ErrorHandler.wrap(apiClient.getDbInfo(), '加载数据库信息');
            AppState.dbInfo = info;

            // 更新侧边栏
            await this.sidebar.loadTables();

            // 更新欢迎页面统计
            this.updateWelcomeStats(info);

            // 更新 header 数据库名
            const dbNameEl = document.getElementById('dbName');
            if (dbNameEl) {
                const name = info.path ? info.path.split('/').pop() : '数据库';
                dbNameEl.textContent = name;
            }

            // 更新侧边栏底部信息
            const dbInfoEl = document.getElementById('dbInfo');
            if (dbInfoEl) {
                dbInfoEl.innerHTML = `
                    <div>${info.table_count} 个表 · ${info.total_rows.toLocaleString()} 行</div>
                    <div>${info.file_size_mb} MB</div>
                `;
            }
        } catch (err) {
            // 静默处理，用户可能还没有选择数据库
        } finally {
            Loading.hide();
        }
    },

    updateWelcomeStats(info) {
        const statsEl = document.getElementById('welcomeStats');
        if (!statsEl || !info) return;

        statsEl.innerHTML = `
            <div class="stat-card">
                <div class="stat-card__value">${info.table_count}</div>
                <div class="stat-card__label">数据表</div>
            </div>
            <div class="stat-card">
                <div class="stat-card__value">${info.total_rows.toLocaleString()}</div>
                <div class="stat-card__label">总行数</div>
            </div>
            <div class="stat-card">
                <div class="stat-card__value">${info.file_size_mb}</div>
                <div class="stat-card__label">MB</div>
            </div>
        `;
    }
};

// 页面加载完成后启动
document.addEventListener('DOMContentLoaded', () => App.init());
